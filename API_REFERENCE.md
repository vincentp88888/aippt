# AI PPTX Generator - API Reference

## Base URL
- **Local:** `http://localhost:5000`
- **Remote:** `https://yourdomain.duckdns.org`

---

## Endpoints

### 1. Health Check
Check if the service is running and Ollama is connected.

**Request:**
```http
GET /health HTTP/1.1
Host: localhost:5000
```

**Response:**
```json
{
  "status": "healthy",
  "ollama": "connected",
  "output_dir": true
}
```

**HTTP Status:** 200 OK

---

### 2. Generate PPTX
Generate a PowerPoint presentation from English description.

**Request:**
```http
POST /generate-pptx HTTP/1.1
Host: localhost:5000
Content-Type: application/json

{
  "description": "Create a presentation about machine learning with sections on supervised and unsupervised learning",
  "template": "professional_v1",
  "title": "Machine Learning 101"
}
```

**Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `description` | string | Yes | Topic/content for presentation (min 20 chars) |
| `template` | string | No | Template name: `professional_v1`, `modern_v2`, `minimalist_v3`. Default: `professional_v1` |
| `title` | string | No | Custom presentation title. If not provided, generated from description |

**Response (Success):**
```json
{
  "success": true,
  "filename": "presentation_20240526_120000.pptx",
  "filepath": "/home/ubuntu/ai-ppt-agent/outputs/presentation_20240526_120000.pptx",
  "download_url": "/download/presentation_20240526_120000.pptx",
  "slide_count": 8
}
```

**Response (Error - No Description):**
```json
{
  "error": "No description provided"
}
```

**HTTP Status:** 
- 200 OK (success)
- 400 Bad Request (missing parameters)
- 500 Internal Server Error (generation failed)
- 503 Service Unavailable (Ollama not connected)

**Time to Complete:** 
- First request: 10-30 seconds (LLM loading + generation)
- Subsequent requests: 5-15 seconds

---

### 3. Download PPTX
Download a previously generated presentation.

**Request:**
```http
GET /download/presentation_20240526_120000.pptx HTTP/1.1
Host: localhost:5000
```

**Response:**
- File content (binary)
- Content-Type: `application/vnd.openxmlformats-officedocument.presentationml.presentation`

**HTTP Status:**
- 200 OK (file found)
- 404 Not Found (file doesn't exist)

---

### 4. List Presentations
List all generated presentations.

**Request:**
```http
GET /list-presentations HTTP/1.1
Host: localhost:5000
```

**Response:**
```json
{
  "presentations": [
    {
      "filename": "presentation_20240526_120000.pptx",
      "created": 1716703200,
      "size_kb": 245.5
    },
    {
      "filename": "presentation_20240526_110000.pptx",
      "created": 1716699600,
      "size_kb": 189.2
    }
  ]
}
```

**HTTP Status:** 200 OK

---

### 5. Get Available Models
List available templates and models.

**Request:**
```http
GET /api/models HTTP/1.1
Host: localhost:5000
```

**Response:**
```json
{
  "templates": [
    "professional_v1",
    "modern_v2",
    "minimalist_v3"
  ]
}
```

**HTTP Status:** 200 OK

---

## Examples

### Example 1: Python Requests

```python
import requests

# Generate PPTX
response = requests.post(
    "http://localhost:5000/generate-pptx",
    json={
        "description": "Cloud computing introduction with AWS, Azure, and GCP overview",
        "template": "modern_v2",
        "title": "Cloud Computing Guide"
    }
)

if response.status_code == 200:
    data = response.json()
    print(f"✓ Generated: {data['filename']}")
    print(f"  Slides: {data['slide_count']}")
    print(f"  Download: {data['download_url']}")
    
    # Download file
    download_resp = requests.get(
        f"http://localhost:5000{data['download_url']}"
    )
    with open(f"download/{data['filename']}", 'wb') as f:
        f.write(download_resp.content)
else:
    print(f"✗ Error: {response.json()['error']}")
```

### Example 2: JavaScript Fetch

```javascript
async function generatePresentation() {
    const response = await fetch('http://localhost:5000/generate-pptx', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            description: 'Web development trends in 2024',
            template: 'professional_v1'
        })
    });
    
    const data = await response.json();
    console.log(`Generated: ${data.filename}`);
    
    // Download
    window.location.href = data.download_url;
}
```

### Example 3: PowerShell cURL

```powershell
$body = @{
    description = "Artificial Intelligence and Machine Learning"
    template = "modern_v2"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://localhost:5000/generate-pptx" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body

$result = $response.Content | ConvertFrom-Json
Write-Output "✓ Created: $($result.filename)"
```

### Example 4: cURL (Linux/Mac)

```bash
curl -X POST http://localhost:5000/generate-pptx \
  -H "Content-Type: application/json" \
  -d '{
    "description": "DevOps best practices and CI/CD pipelines",
    "template": "professional_v1"
  }'
```

---

## Rate Limiting
Currently no rate limiting. In production, add:
- Max 5 concurrent requests
- 100 requests/hour per IP
- Request timeout: 2 minutes

---

## Error Handling

### Common Error Codes

| Code | Cause | Solution |
|------|-------|----------|
| 400 | Missing description | Provide `description` parameter |
| 404 | File not found | Check filename, may have been deleted |
| 500 | Generation failed | Check Ollama logs, try different description |
| 503 | Ollama unavailable | Start Ollama: `ollama serve` |

### Error Response Format
```json
{
  "error": "Description of what went wrong"
}
```

---

## Performance

**Processing Time Breakdown:**
- Ollama inference: 5-15 seconds
- PPTX generation: 1-2 seconds
- File I/O: <1 second
- **Total: 6-18 seconds**

**File Size:** 200-400 KB per presentation

**Memory Usage:**
- Flask: ~50 MB
- Ollama: 5-8 GB (for llama3.1:8b model)
- Generated PPTX: <1 MB each

---

## CORS Headers

For web applications, enable CORS:

```python
from flask_cors import CORS
app = Flask(__name__)
CORS(app)
```

Then install: `pip install flask-cors`

---

## Authentication

To add API key authentication, modify `app.py`:

```python
def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        key = request.headers.get('X-API-Key')
        if key != os.getenv('API_KEY'):
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/generate-pptx', methods=['POST'])
@require_api_key
def generate_pptx():
    # ... existing code
```

Add to `.env`:
```
API_KEY=your-secret-key-here
```

---

## Deployment Checklist

- [ ] Ollama service running
- [ ] Flask app running
- [ ] HTTPS configured
- [ ] DuckDNS updated
- [ ] Firewall rules: ports 80, 443, 5000 open
- [ ] SSL certificate valid
- [ ] Error logging enabled
- [ ] Backup strategy for outputs/

