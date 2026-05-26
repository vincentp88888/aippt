from flask import Flask, request, jsonify, send_file
from ollama_client import OllamaClient
from pptx_generator import PPTXGenerator
from config import FLASK_PORT, FLASK_ENV, OUTPUT_DIR
import logging
import os
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Initialize Ollama client
try:
    ollama = OllamaClient()
except Exception as e:
    logger.error(f"Failed to initialize Ollama: {str(e)}")
    ollama = None

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    status = {
        "status": "healthy",
        "ollama": "connected" if ollama else "disconnected",
        "output_dir": os.path.exists(OUTPUT_DIR)
    }
    return jsonify(status), 200

@app.route('/api/models', methods=['GET'])
def get_models():
    """Get available models"""
    templates = list(PPTXGenerator.COLORS.keys())
    return jsonify({"templates": templates}), 200

@app.route('/generate-pptx', methods=['POST'])
def generate_pptx():
    """
    Generate PPTX from English description
    
    Request JSON:
    {
        "description": "Your presentation topic...",
        "template": "professional_v1",  # optional
        "title": "Custom Title"         # optional
    }
    """
    try:
        if not ollama:
            return jsonify({"error": "Ollama service not available"}), 503
        
        data = request.json
        description = data.get('description', '').strip()
        template = data.get('template', 'professional_v1')
        custom_title = data.get('title', '')
        
        if not description:
            return jsonify({"error": "No description provided"}), 400
        
        logger.info(f"Generating PPTX from: {description[:50]}...")
        
        # Generate structure from LLM
        slide_structure = ollama.generate_slides_structure(description)
        
        # Override title if provided
        if custom_title:
            slide_structure['title'] = custom_title
        
        # Create PPTX
        generator = PPTXGenerator(template_name=template)
        
        # Add title slide
        generator.add_title_slide(
            slide_structure.get('title', 'Presentation'),
            slide_structure.get('subtitle', '')
        )
        
        # Add content slides
        for slide_data in slide_structure.get('slides', []):
            slide_type = slide_data.get('type', 'content')
            title = slide_data.get('title', 'Slide')
            content = slide_data.get('content', [])
            
            if slide_type == 'content':
                generator.add_content_slide(title, content)
            elif slide_type == 'conclusion':
                generator.add_conclusion_slide(title, ' '.join(content) if content else '')
        
        # Add conclusion slide
        generator.add_conclusion_slide("Thank You", "Questions?")
        
        # Save PPTX
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"presentation_{timestamp}.pptx"
        filepath = generator.save(filename)
        
        return jsonify({
            "success": True,
            "filename": filename,
            "filepath": filepath,
            "download_url": f"/download/{filename}",
            "slide_count": len(generator.prs.slides)
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating PPTX: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/download/<filename>', methods=['GET'])
def download_pptx(filename):
    """Download generated PPTX"""
    try:
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        # Security check: prevent directory traversal
        if '..' in filename or filepath.startswith('/'):
            return jsonify({"error": "Invalid filename"}), 400
        
        if os.path.exists(filepath):
            logger.info(f"Downloading: {filename}")
            return send_file(
                filepath,
                as_attachment=True,
                download_name=filename,
                mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation'
            )
        return jsonify({"error": "File not found"}), 404
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/list-presentations', methods=['GET'])
def list_presentations():
    """List all generated presentations"""
    try:
        if not os.path.exists(OUTPUT_DIR):
            return jsonify({"presentations": []}), 200
        
        files = [
            {
                "filename": f,
                "created": os.path.getctime(os.path.join(OUTPUT_DIR, f)),
                "size_kb": os.path.getsize(os.path.join(OUTPUT_DIR, f)) / 1024
            }
            for f in os.listdir(OUTPUT_DIR)
            if f.endswith('.pptx')
        ]
        
        files.sort(key=lambda x: x['created'], reverse=True)
        return jsonify({"presentations": files}), 200
    except Exception as e:
        logger.error(f"Error listing presentations: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def server_error(error):
    logger.error(f"Server error: {str(error)}")
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    logger.info(f"Starting AI PPTX Agent on port {FLASK_PORT}")
    logger.info(f"Environment: {FLASK_ENV}")
    app.run(
        host='0.0.0.0',
        port=FLASK_PORT,
        debug=(FLASK_ENV == 'development'),
        threaded=True
    )
