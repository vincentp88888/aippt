# AI PPTX Generator - Architecture & Implementation Guide

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Windows 11 / Ubuntu                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         Flask Web Application (Port 5000)           │   │
│  │  ├── /generate-pptx      (POST)                     │   │
│  │  ├── /download/<file>    (GET)                      │   │
│  │  ├── /health             (GET)                      │   │
│  │  └── /list-presentations (GET)                      │   │
│  └────────────────┬──────────────────────────────────┘   │
│                   │                                        │
│                   ▼                                        │
│  ┌─────────────────────────────────────────────────────┐   │
│  │    Ollama Client (http://localhost:11434)           │   │
│  │    ├── Model: llama3.1:8b                           │   │
│  │    ├── Memory: ~6-8 GB                              │   │
│  │    └── Response time: 5-15 seconds                  │   │
│  └────────────────┬──────────────────────────────────┘   │
│                   │                                        │
│                   ▼                                        │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         PPTX Generator                              │   │
│  │  ├── python-pptx library                            │   │
│  │  ├── Professional templates                         │   │
│  │  └── Output: outputs/ directory                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘

AWS EC2 (Optional):
┌──────────────────────────────────────────────────────────────┐
│              Ubuntu 22.04 LTS (EC2 t3.micro)                 │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌───────────────────────────────────────────────────────┐  │
│  │         Nginx (Port 80/443 → Port 5000)              │  │
│  │  ├── HTTPS with Let's Encrypt certificate            │  │
│  │  ├── Reverse proxy to Flask                          │  │
│  │  └── Security headers                                │  │
│  └────────────────┬───────────────────────────────────┘  │
│                   │                                       │
│                   ▼                                       │
│  ┌───────────────────────────────────────────────────────┐  │
│  │      Flask App (Systemd service)                     │  │
│  │      Ollama (Systemd service)                        │  │
│  └───────────────────────────────────────────────────────┘  │
│                                                              │
│  DuckDNS Integration:                                       │
│  ├── Domain: yourdomain.duckdns.org                        │
│  ├── Cron job updates IP every 5 minutes                   │
│  └── Dynamic DNS for free tier EC2                         │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## Data Flow

### 1. Request Processing
```
User Input
    │
    ▼
POST /generate-pptx
{description: "..."}
    │
    ▼
Flask validates request
    │
    ▼
OllamaClient.generate_slides_structure()
    │
    ├─ Format prompt for LLM
    │
    ├─ Send to Ollama at localhost:11434
    │
    ├─ Llama 3.1:8b processes prompt
    │
    └─ Returns JSON slide structure
    │
    ▼
PPTXGenerator.generate()
    │
    ├─ Create title slide
    │
    ├─ Add content slides
    │
    ├─ Add conclusion slide
    │
    └─ Apply template styling
    │
    ▼
Save to outputs/
    │
    ▼
Return download URL
```

---

## Installation Paths

### Windows 11 Local Development
```
C:\Users\itpan\ai-ppt-agent\
├── venv/                    (Python virtual environment)
├── app.py                   (Flask server)
├── config.py               (Configuration)
├── ollama_client.py        (LLM integration)
├── pptx_generator.py       (Presentation creation)
├── outputs/                (Generated PPTXs)
├── .env                    (Environment variables)
└── requirements.txt        (Python dependencies)

Ollama:
C:\Users\{username}\AppData\Local\Ollama\
├── ollama.exe
└── models/                 (Downloaded models)
    └── llama3.1:8b         (~4.7 GB)
```

### Ubuntu EC2 Deployment
```
/home/ubuntu/ai-ppt-agent/
├── venv/                   (Python virtual environment)
├── app.py
├── config.py
├── ollama_client.py
├── pptx_generator.py
├── outputs/                (Persistent volume: ~100GB free)
├── .env
├── requirements.txt
└── ppt-agent.service       (Systemd service file)

/usr/bin/ollama             (Ollama executable)
/root/.ollama/              (Ollama data directory)

/etc/systemd/system/
├── ollama.service
└── ppt-agent.service

/etc/nginx/
├── sites-available/ai-ppt-agent
└── sites-enabled/ai-ppt-agent

/etc/letsencrypt/          (SSL certificates)
```

---

## Configuration Management

### Environment Variables (`.env`)
```bash
# LLM Configuration
OLLAMA_MODEL=llama3.1:8b
OLLAMA_BASE_URL=http://localhost:11434

# Flask Configuration
FLASK_ENV=development      # or 'production'
FLASK_PORT=5000

# Application
OUTPUT_DIR=outputs
LOG_LEVEL=INFO

# AWS Deployment Only
DATABASE_URL=              # For future use
SECRET_KEY=                # For sessions
```

### Setting Variables

**Windows:**
```powershell
# Edit .env file
notepad .env

# Or set in PowerShell (current session only)
$env:OLLAMA_MODEL = "llama3.1:8b"
```

**Ubuntu:**
```bash
# Edit .env file
nano .env

# Or set in terminal
export OLLAMA_MODEL="llama3.1:8b"

# Permanent in systemd
sudo nano /etc/systemd/system/ppt-agent.service
# Add Environment= lines
```

---

## Memory Requirements

### Windows 11 Local
- **Minimum:** 8 GB RAM
  - Windows: 4 GB
  - Ollama (llama3.1:8b): 4-6 GB (quantized)
  - Flask: ~100 MB

- **Recommended:** 16 GB RAM
  - Windows: 4-6 GB
  - Ollama: 8 GB
  - Flask + OS: 2-4 GB

### AWS EC2 t3.micro (Free Tier)
- **Memory:** 1 GB
- **Issue:** Not enough for Ollama!
- **Solution:** 
  - Use smaller model: `ollama pull llama2:7b`
  - Or upgrade to t3.small (2 GB) - $0.01/hour
  - Or t3.medium (4 GB) - $0.04/hour

### Disk Space
- **Windows:** 5-10 GB minimum
  - OS: 20 GB
  - Ollama models: 5 GB per model
  - Generated PPTX: 0.2 MB each

- **AWS:** 30 GB free tier storage included
  - Keep outputs on separate volume

---

## Performance Tuning

### 1. Faster LLM Responses
```python
# In ollama_client.py - reduce context/creativity
response = requests.post(
    f"{self.base_url}/api/generate",
    json={
        "temperature": 0.5,  # Lower = faster, more consistent
        "top_k": 10,         # Reduce from 40
        "top_p": 0.7,        # Reduce from 0.9
    }
)
```

### 2. Caching Slide Structures
```python
# Add Redis caching (optional)
import redis
cache = redis.Redis(host='localhost', port=6379)

def generate_slides_structure(self, description: str):
    cache_key = f"slides:{hash(description)}"
    cached = cache.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # ... generate ...
    cache.setex(cache_key, 3600, json.dumps(result))
    return result
```

### 3. Batch Processing
```python
# Process multiple requests in queue
from celery import Celery

app.celery = Celery(app.name)

@app.route('/generate-pptx-async', methods=['POST'])
def generate_async():
    task = generate_pptx_task.delay(request.json)
    return {"task_id": task.id}
```

---

## Security Considerations

### 1. Input Validation
```python
from pydantic import BaseModel, validator

class GenerateRequest(BaseModel):
    description: str
    template: str = "professional_v1"
    
    @validator('description')
    def description_not_empty(cls, v):
        if len(v.strip()) < 10:
            raise ValueError('Description too short')
        if len(v) > 5000:
            raise ValueError('Description too long')
        return v
```

### 2. Rate Limiting
```python
from flask_limiter import Limiter

limiter = Limiter(
    app=app,
    key_func=lambda: request.remote_addr,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/generate-pptx', methods=['POST'])
@limiter.limit("5 per minute")
def generate_pptx():
    # ...
```

### 3. HTTPS Only (AWS)
```nginx
# In nginx.conf
if ($scheme != "https") {
    return 301 https://$server_name$request_uri;
}
```

### 4. Authentication
```python
from functools import wraps

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != os.getenv('API_KEY'):
            return jsonify({"error": "Invalid API key"}), 401
        return f(*args, **kwargs)
    return decorated_function
```

---

## Monitoring & Logging

### Windows Monitoring
```powershell
# Check memory usage
Get-Process | where {$_.Name -like "*python*"}

# View Flask logs
Get-Content -Path "app.log" -Tail 50 -Wait

# Check Ollama
curl http://localhost:11434/api/tags
```

### Ubuntu Monitoring
```bash
# Check system resources
top
htop              # If installed
free -h           # Memory
df -h             # Disk space

# View Flask logs
journalctl -u ppt-agent -f

# View Ollama logs
journalctl -u ollama -f

# Monitor in real-time
journalctl -u ppt-agent -u ollama -f
```

### Log File Locations
```
Windows: C:\Users\itpan\ai-ppt-agent\logs\
Ubuntu:  journalctl (no files)
        /var/log/nginx/ai-ppt-agent_access.log
        /var/log/nginx/ai-ppt-agent_error.log
```

---

## Backup & Recovery

### Backup Strategy
```bash
# Weekly backup of outputs
tar -czf outputs_backup_$(date +%Y%m%d).tar.gz outputs/

# Keep 4 weeks of backups
find . -name "outputs_backup_*.tar.gz" -mtime +28 -delete

# Store in AWS S3
aws s3 sync outputs/ s3://my-bucket/presentations/
```

### Disaster Recovery
```bash
# If PPTX generation fails, restore from backup
tar -xzf outputs_backup_20240526.tar.gz

# If model is corrupted, re-download
ollama pull llama3.1:8b

# If database corrupted (future), restore from backup
```

---

## Upgrading

### Upgrading Ollama Model
```bash
# On EC2
ollama pull llama3.1:70b    # Larger, slower, smarter
ollama pull llama3:latest

# Update app to use new model
nano .env
# Change: OLLAMA_MODEL=llama3:latest
systemctl restart ppt-agent
```

### Upgrading Python Packages
```bash
# Check for updates
pip list --outdated

# Update specific package
pip install --upgrade python-pptx

# Update all (careful!)
pip install --upgrade -r requirements.txt
```

---

## Troubleshooting Decision Tree

```
Problem: "Ollama connection refused"
├─ Windows:
│  └─ Run: ollama serve
├─ AWS:
│  ├─ Check: sudo systemctl status ollama
│  └─ Restart: sudo systemctl restart ollama
└─ Verify: curl http://localhost:11434/api/tags

Problem: "PPTX generation timeout"
├─ Check memory: free -h (should be >1GB)
├─ Check Ollama: curl http://localhost:11434/api/tags
├─ Try smaller prompt
└─ Upgrade instance size (costs money)

Problem: "Module not found" (Python)
├─ Check venv active: (venv) should show
├─ Reinstall: pip install -r requirements.txt
└─ Check Python: python --version

Problem: "Port 5000 in use"
├─ Find process: lsof -i :5000
├─ Kill process: kill -9 <PID>
└─ Or change port in .env: FLASK_PORT=5001

Problem: "File download fails"
├─ Check file exists: ls outputs/
├─ Check permissions: chmod 644 outputs/*.pptx
├─ Check disk space: df -h
└─ Restart Flask: systemctl restart ppt-agent
```

---

## Next Steps & Extensions

### Phase 1: Additional Features
- [ ] Web UI (HTML/CSS/JS frontend)
- [ ] Image insertion in slides
- [ ] Custom color schemes per template
- [ ] Presentation history database
- [ ] User authentication

### Phase 2: Advanced AI
- [ ] Multi-language support
- [ ] Slide speaker notes generation
- [ ] Automatic research from URLs
- [ ] GPT integration for better prompts
- [ ] Image generation (Stable Diffusion)

### Phase 3: Enterprise
- [ ] Multi-tenant support
- [ ] Audit logging
- [ ] Presentation versioning
- [ ] Team collaboration
- [ ] Analytics dashboard

