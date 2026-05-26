import requests
import json
import logging
from config import OLLAMA_BASE_URL, OLLAMA_MODEL

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model
        self._verify_connection()
        
    def _verify_connection(self):
        """Verify Ollama server is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                logger.info(f"✓ Connected to Ollama at {self.base_url}")
            else:
                logger.warning(f"Ollama returned status {response.status_code}")
        except Exception as e:
            logger.error(f"Cannot connect to Ollama: {str(e)}")
            logger.error(f"Make sure Ollama is running: 'ollama serve'")
    
    def generate_content(self, prompt: str, temperature: float = 0.7) -> str:
        """Generate content using Ollama Llama 3.1:8b"""
        try:
            logger.info(f"Generating content with {self.model}...")
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "temperature": temperature,
                    "top_k": 40,
                    "top_p": 0.9,
                    "stream": False
                },
                timeout=120
            )
            response.raise_for_status()
            result = response.json()["response"]
            logger.info("✓ Content generated successfully")
            return result
        except requests.exceptions.Timeout:
            raise Exception("Ollama request timed out. The model might be too large for your system.")
        except requests.exceptions.ConnectionError:
            raise Exception(f"Cannot connect to Ollama at {self.base_url}. Is it running?")
        except Exception as e:
            raise Exception(f"Ollama error: {str(e)}")
    
    def generate_slides_structure(self, description: str) -> dict:
        """Generate slide structure from English description"""
        prompt = f"""Based on this description, create a PowerPoint outline with 5-8 slides:
"{description}"

Return ONLY valid JSON in this exact format (no markdown, no extra text):
{{
  "title": "Presentation Title",
  "subtitle": "Concise subtitle",
  "slides": [
    {{
      "title": "Slide Title",
      "content": ["Bullet point 1", "Bullet point 2", "Bullet point 3"],
      "type": "content"
    }}
  ]
}}

Rules:
- title and subtitle: max 60 chars each
- Each slide should have 3-5 bullet points
- content must be array of strings
- type should be either "content", "title", or "conclusion"
- Return valid JSON only"""
        
        response = self.generate_content(prompt)
        
        # Clean response (remove markdown code blocks if present)
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        
        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response: {response}")
            # Return default structure
            return {
                "title": "Generated Presentation",
                "subtitle": description[:60],
                "slides": [
                    {
                        "title": "Content",
                        "content": description.split('.')[:3],
                        "type": "content"
                    }
                ]
            }
