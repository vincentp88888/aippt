# AI-Powered PPTX Generator Setup Guide
## Complete Step-by-Step Instructions

### Project Overview
Create professional PowerPoint presentations from simple English descriptions using:
- **Local LLM**: Ollama with Llama 3.1:8b
- **Backend**: Python with Flask/FastAPI
- **PPTX Creation**: python-pptx library
- **Deployment**: AWS EC2 Ubuntu free tier + DuckDNS

---

## PHASE 1: LOCAL DEVELOPMENT (Windows 11)

### Step 1: Install Ollama
1. Download from: https://ollama.ai
2. Run the installer on Windows 11
3. Launch Ollama application (runs in system tray)

### Step 2: Pull Llama 3.1:8b Model
```powershell
ollama pull llama3.1:8b
```
- First run takes ~10-15 minutes (downloads ~4.7GB)
- Verify installation:
```powershell
ollama list
```

### Step 3: Start Ollama Server
```powershell
ollama serve
# Runs on http://localhost:11434
```
Keep this terminal open in the background.

### Step 4: Set Up Python Environment (Windows 11)

#### Option A: Using venv (Recommended)
```powershell
# Navigate to project directory
cd c:\Users\itpan\ai-ppt-agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Option B: Using Conda
```powershell
conda create --name ppt-agent python=3.11
conda activate ppt-agent
```

### Step 5: Install Python Dependencies
```powershell
pip install --upgrade pip

# Core dependencies
pip install python-pptx==0.6.21
pip install requests==2.31.0
pip install flask==3.0.0
# OR
pip install fastapi==0.104.1
pip install uvicorn==0.24.0

# LLM integration
pip install ollama==0.1.6

# Utilities
pip install python-dotenv==1.0.0
pip install pydantic==2.5.0
```

Create `requirements.txt`:
```
python-pptx==0.6.21
requests==2.31.0
flask==3.0.0
ollama==0.1.6
python-dotenv==1.0.0
pydantic==2.5.0
```

### Step 6: Create Project Structure
```
ai-ppt-agent/
├── app.py                      # Main Flask/FastAPI app
├── config.py                   # Configuration
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── ollama_client.py           # Ollama integration
├── pptx_generator.py          # PPTX creation logic
├── templates/
│   ├── professional_v1.py     # Template 1
│   ├── modern_v2.py           # Template 2
│   └── minimalist_v3.py       # Template 3
├── outputs/                   # Generated PPTXs
├── static/
│   └── css/
└── tests/
    └── test_pptx.py
```

### Step 7: Create Core Python Files

#### config.py
```python
import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
FLASK_ENV = os.getenv("FLASK_ENV", "development")
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
OUTPUT_DIR = "outputs"
```

#### .env (Windows Local)
```
OLLAMA_MODEL=llama3.1:8b
OLLAMA_BASE_URL=http://localhost:11434
FLASK_ENV=development
FLASK_PORT=5000
```

#### ollama_client.py
```python
import requests
import json
from config import OLLAMA_BASE_URL, OLLAMA_MODEL

class OllamaClient:
    def __init__(self, base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model
        
    def generate_content(self, prompt: str) -> str:
        """Generate content using Ollama Llama 3.1:8b"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "temperature": 0.7,
                    "top_k": 40,
                    "top_p": 0.9,
                    "stream": False
                },
                timeout=120
            )
            response.raise_for_status()
            return response.json()["response"]
        except Exception as e:
            raise Exception(f"Ollama error: {str(e)}")
    
    def generate_slides_structure(self, description: str) -> dict:
        """Generate slide structure from English description"""
        prompt = f"""Based on this description, create a PowerPoint outline:
"{description}"

Return JSON format:
{{
  "title": "Presentation Title",
  "subtitle": "Subtitle",
  "slides": [
    {{
      "title": "Slide Title",
      "content": ["Bullet point 1", "Bullet point 2"],
      "type": "content"
    }}
  ]
}}

Only return valid JSON, no other text."""
        
        response = self.generate_content(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"title": "Generated Presentation", "slides": []}
```

#### pptx_generator.py
```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
import os
from config import OUTPUT_DIR

class PPTXGenerator:
    def __init__(self, template_name="professional_v1"):
        self.template_name = template_name
        self.prs = Presentation()
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(7.5)
        
    def add_title_slide(self, title: str, subtitle: str):
        """Add title slide"""
        slide_layout = self.prs.slide_layouts[0]  # Title slide layout
        slide = self.prs.slides.add_slide(slide_layout)
        
        title_shape = slide.shapes.title
        subtitle_shape = slide.placeholders[1]
        
        title_shape.text = title
        subtitle_shape.text = subtitle
        
        # Style title
        self._style_text_frame(title_shape.text_frame, size=54, bold=True)
        self._style_text_frame(subtitle_shape.text_frame, size=32)
        
    def add_content_slide(self, title: str, content_list: list):
        """Add content slide with bullets"""
        slide_layout = self.prs.slide_layouts[1]  # Title and content layout
        slide = self.prs.slides.add_slide(slide_layout)
        
        title_shape = slide.shapes.title
        title_shape.text = title
        self._style_text_frame(title_shape.text_frame, size=44, bold=True)
        
        # Add content
        body_shape = slide.placeholders[1]
        text_frame = body_shape.text_frame
        text_frame.clear()
        
        for i, item in enumerate(content_list):
            if i == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            p.text = item
            p.level = 0
            p.font.size = Pt(24)
        
    def add_blank_slide(self, title: str, content_html: str = ""):
        """Add blank slide with title"""
        slide_layout = self.prs.slide_layouts[6]  # Blank layout
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Add title box
        left = Inches(0.5)
        top = Inches(0.5)
        width = Inches(9)
        height = Inches(1)
        title_box = slide.shapes.add_textbox(left, top, width, height)
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        p = title_frame.paragraphs[0]
        p.text = title
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue
        
    def _style_text_frame(self, text_frame, size=24, bold=False, color=None):
        """Apply styling to text frame"""
        if color is None:
            color = RGBColor(0, 0, 0)
        
        for paragraph in text_frame.paragraphs:
            paragraph.font.size = Pt(size)
            paragraph.font.bold = bold
            paragraph.font.color.rgb = color
            
    def save(self, filename: str) -> str:
        """Save presentation"""
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(OUTPUT_DIR, filename)
        self.prs.save(filepath)
        return filepath
```

#### app.py (Flask)
```python
from flask import Flask, request, jsonify, send_file
from ollama_client import OllamaClient
from pptx_generator import PPTXGenerator
from config import FLASK_PORT, FLASK_ENV
import json
import os
from datetime import datetime

app = Flask(__name__)
ollama = OllamaClient()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/generate-pptx', methods=['POST'])
def generate_pptx():
    """Generate PPTX from English description"""
    try:
        data = request.json
        description = data.get('description', '')
        
        if not description:
            return jsonify({"error": "No description provided"}), 400
        
        # Generate structure from LLM
        slide_structure = ollama.generate_slides_structure(description)
        
        # Create PPTX
        generator = PPTXGenerator(template_name="professional_v1")
        
        # Add title slide
        generator.add_title_slide(
            slide_structure.get('title', 'Presentation'),
            slide_structure.get('subtitle', '')
        )
        
        # Add content slides
        for slide in slide_structure.get('slides', []):
            if slide.get('type') == 'content':
                generator.add_content_slide(
                    slide.get('title', ''),
                    slide.get('content', [])
                )
        
        # Save PPTX
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"presentation_{timestamp}.pptx"
        filepath = generator.save(filename)
        
        return jsonify({
            "success": True,
            "filename": filename,
            "path": filepath,
            "download_url": f"/download/{filename}"
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/download/<filename>', methods=['GET'])
def download_pptx(filename):
    """Download generated PPTX"""
    filepath = os.path.join('outputs', filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({"error": "File not found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=FLASK_PORT, debug=(FLASK_ENV == 'development'))
```

### Step 8: Test Locally

**Terminal 1 - Ollama:**
```powershell
ollama serve
```

**Terminal 2 - Flask App:**
```powershell
cd c:\Users\itpan\ai-ppt-agent
.\venv\Scripts\Activate.ps1
python app.py
```

**Terminal 3 - Test with curl:**
```powershell
$body = @{
    description = "Create a presentation about machine learning basics with sections on supervised learning, unsupervised learning, and neural networks"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/generate-pptx" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

Or use Python requests:
```python
import requests
response = requests.post(
    "http://localhost:5000/generate-pptx",
    json={"description": "Python basics tutorial"}
)
print(response.json())
```

---

## PHASE 2: AWS EC2 DEPLOYMENT

### Step 9: Prepare for AWS Deployment

#### Create deployment files:

**deploy.sh** (for Ubuntu)
```bash
#!/bin/bash
set -e

echo "=== Updating system ==="
sudo apt-get update
sudo apt-get upgrade -y

echo "=== Installing Python 3.11 ==="
sudo apt-get install -y python3.11 python3.11-venv python3-pip

echo "=== Installing Ollama ==="
curl https://ollama.ai/install.sh | sh

echo "=== Pulling Llama 3.1:8b ==="
ollama pull llama3.1:8b &

echo "=== Setting up Python environment ==="
cd /home/ubuntu/ai-ppt-agent
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "=== Installation complete ==="
```

**systemd service file: ppt-agent.service**
```ini
[Unit]
Description=AI PPTX Agent Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/ai-ppt-agent
Environment="PATH=/home/ubuntu/ai-ppt-agent/venv/bin"
ExecStart=/home/ubuntu/ai-ppt-agent/venv/bin/python app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Step 10: Create EC2 Instance (Free Tier)

1. Go to AWS EC2 Console
2. Click "Launch Instances"
3. **Configuration:**
   - AMI: Ubuntu 22.04 LTS (free tier eligible)
   - Instance type: t3.micro (free tier)
   - Storage: 30GB gp3 (free tier includes 30GB)
   - Security Group: Allow SSH (22), HTTP (80), HTTPS (443), Custom TCP (5000, 11434)

4. **Create key pair:**
   - Download `.pem` file to `C:\Users\itpan\.ssh\`
   - Set permissions:
   ```powershell
   icacls "C:\Users\itpan\.ssh\your-key.pem" /inheritance:r /grant:r "%USERNAME%:F"
   ```

### Step 11: Configure DuckDNS

1. Go to https://www.duckdns.org
2. Sign in with Google/GitHub
3. Create domain: `yourdomain.duckdns.org`
4. Copy token

5. On EC2 instance, set up DuckDNS updater:
```bash
mkdir -p ~/.duckdns
cat > ~/.duckdns/duck.sh << 'EOF'
#!/bin/bash
DOMAIN=yourdomain
TOKEN=your_token_here
curl "https://www.duckdns.org/update?domains=${DOMAIN}&token=${TOKEN}&ip="
EOF

chmod 700 ~/.duckdns/duck.sh

# Add to crontab (runs every 5 minutes)
(crontab -l 2>/dev/null; echo "*/5 * * * * ~/.duckdns/duck.sh >/dev/null 2>&1") | crontab -
```

### Step 12: Deploy to EC2

```powershell
# Connect to EC2
ssh -i "C:\Users\itpan\.ssh\your-key.pem" ubuntu@your-instance-ip

# Once connected:
cd ~
git clone https://github.com/yourusername/ai-ppt-agent.git
cd ai-ppt-agent

# Run deployment script
bash deploy.sh

# Start Ollama in background
ollama serve &

# Start Flask app with systemd
sudo cp ppt-agent.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable ppt-agent
sudo systemctl start ppt-agent

# Verify
sudo systemctl status ppt-agent
```

### Step 13: Set Up HTTPS with Let's Encrypt

```bash
sudo apt-get install -y certbot python3-certbot-nginx

# Generate certificate
sudo certbot certonly --standalone -d yourdomain.duckdns.org

# Auto-renew
sudo systemctl enable certbot.timer
```

### Step 14: Configure Nginx Reverse Proxy

```bash
sudo apt-get install -y nginx

# Create config
sudo nano /etc/nginx/sites-available/ai-ppt-agent
```

**Nginx config:**
```nginx
server {
    listen 443 ssl;
    server_name yourdomain.duckdns.org;

    ssl_certificate /etc/letsencrypt/live/yourdomain.duckdns.org/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.duckdns.org/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

server {
    listen 80;
    server_name yourdomain.duckdns.org;
    return 301 https://$server_name$request_uri;
}
```

```bash
sudo ln -s /etc/nginx/sites-available/ai-ppt-agent /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## PHASE 3: TESTING & USAGE

### Local Testing
```powershell
curl -X POST http://localhost:5000/generate-pptx `
  -ContentType "application/json" `
  -Body '{"description":"AI and Machine Learning overview"}'
```

### Remote Testing (AWS)
```bash
curl -X POST https://yourdomain.duckdns.org/generate-pptx \
  -H "Content-Type: application/json" \
  -d '{"description":"Cloud computing basics"}'
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Ollama connection refused | Ensure `ollama serve` is running |
| Module not found | Run `pip install -r requirements.txt` |
| Port already in use | Change FLASK_PORT in .env |
| HTTPS certificate error | Check DuckDNS domain is accessible |
| EC2 too slow | Increase instance size (costs money) or optimize |

---

## Next Steps

1. Add more templates (modern, minimalist, corporate)
2. Create web UI for easier interaction
3. Add image/chart support
4. Implement user authentication
5. Add presentation history/management

