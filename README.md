# AI-Powered PPTX Generator

Generate professional PowerPoint presentations from simple English descriptions using Ollama (Llama 3.1) and Python.

## 🎯 Quick Overview

**Transform English → Professional PowerPoint**

```
Input:  "Create a presentation about machine learning basics"
        ↓
        Ollama + Llama 3.1:8b processes your description
        ↓
Output: Beautiful PPTX with 7-8 slides ready to present
```

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Windows 11 or Ubuntu
- Python 3.8+
- 8+ GB RAM
- Internet (for model download)

### Step 1: Install Ollama
```powershell
# Download from https://ollama.ai
# Run installer
# Verify: curl http://localhost:11434/api/tags
```

### Step 2: Download Model (one-time, ~10 minutes)
```powershell
ollama pull llama3.1:8b
# This downloads ~4.7GB - do this once
```

### Step 3: Clone & Setup Project
```powershell
cd c:\Users\itpan\ai-ppt-agent
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Step 4: Run (Two terminals)

**Terminal 1:**
```powershell
ollama serve
# Keep this running
```

**Terminal 2:**
```powershell
.\venv\Scripts\Activate.ps1
python app.py
# Flask server on http://localhost:5000
```

### Step 5: Generate Your First PPTX
```powershell
# In any terminal with Python/requests
python -c "
import requests
r = requests.post('http://localhost:5000/generate-pptx', 
  json={'description': 'Python programming for beginners'})
print(r.json())
"
```

Done! Check `outputs/` folder for your PPTX.

---

## 📚 Complete Guides

### For Local Development (Windows 11)
→ Read [QUICKSTART_WINDOWS.md](QUICKSTART_WINDOWS.md) (10-minute setup)

### For Full Setup (AWS Deployment)
→ Read [SETUP_GUIDE.md](SETUP_GUIDE.md) (Complete 3-phase guide)

### For API Integration
→ Read [API_REFERENCE.md](API_REFERENCE.md) (All endpoints & examples)

### For Architecture & Optimization
→ Read [ARCHITECTURE.md](ARCHITECTURE.md) (System design & troubleshooting)

---

## 📂 Project Structure

```
ai-ppt-agent/
├── 📋 Documentation (read these first!)
│   ├── README.md                    ← You are here
│   ├── QUICKSTART_WINDOWS.md        ← Start here for Windows
│   ├── SETUP_GUIDE.md               ← Complete AWS guide
│   ├── API_REFERENCE.md             ← API endpoints
│   └── ARCHITECTURE.md              ← System design
│
├── 🐍 Python Application
│   ├── app.py                       ← Flask web server
│   ├── config.py                    ← Configuration
│   ├── ollama_client.py             ← LLM integration
│   ├── pptx_generator.py            ← PPTX creation
│   ├── requirements.txt             ← Python dependencies
│   └── .env                         ← Environment variables
│
├── 🚀 Deployment Files (AWS)
│   ├── deploy.sh                    ← Automated AWS setup
│   ├── setup-duckdns.sh             ← Dynamic DNS config
│   ├── ppt-agent.service            ← Systemd service
│   └── nginx-config.conf            ← Reverse proxy setup
│
├── 📁 Runtime Directories
│   ├── outputs/                     ← Generated PPTX files
│   ├── venv/                        ← Python virtual environment
│   └── tests/                       ← Unit tests
│
└── 📝 Config Files
    ├── .gitignore                   ← Git ignore rules
    ├── .env                         ← Secrets (not in git)
    └── package.json                 ← Node.js dependencies (legacy)
```

---

## ✨ Features

### Current
- ✅ Generate PPTX from English descriptions
- ✅ 3 professional templates (professional, modern, minimalist)
- ✅ Auto-generate slide structure with AI
- ✅ Local Ollama integration (no internet needed during inference)
- ✅ Web API for easy integration
- ✅ Flask-based web server

### Coming Soon
- 🔄 Web UI (dashboard)
- 🔄 Image insertion in slides
- 🔄 Speaker notes generation
- 🔄 Multi-language support
- 🔄 Database for presentation history

---

## 🔧 System Requirements

### Windows 11 Development
| Component | Requirement | Notes |
|-----------|------------|-------|
| **OS** | Windows 11 | Windows 10 may work |
| **RAM** | 8+ GB | 6GB minimum, 16GB recommended |
| **Disk** | 10 GB free | 5GB for Ollama, 5GB overhead |
| **CPU** | Any modern CPU | Intel/AMD i5/Ryzen 5+ |
| **Python** | 3.8 - 3.11 | 3.11 recommended |

### AWS EC2 Deployment
| Component | Setting | Cost |
|-----------|---------|------|
| **Instance** | t3.micro | Free tier (first 12 months) |
| **OS** | Ubuntu 22.04 LTS | Free |
| **Storage** | 30 GB | Free tier included |
| **⚠️ Warning** | t3.micro only has 1GB RAM | Not enough for Ollama! |
| **Solution** | Upgrade to t3.small (2GB) | ~$0.01/hour = $7/month |

---

## 📡 API Endpoints

### Generate Presentation
```bash
POST /generate-pptx
Content-Type: application/json

{
  "description": "Your topic here",
  "template": "professional_v1",
  "title": "Optional custom title"
}
```

### Download File
```bash
GET /download/presentation_20240526_120000.pptx
```

### List All Presentations
```bash
GET /list-presentations
```

### Health Check
```bash
GET /health
```

→ Full API docs in [API_REFERENCE.md](API_REFERENCE.md)

---

## 🎨 Available Templates

1. **professional_v1** (Dark Blue)
   - Corporate, formal presentations
   - Primary color: Navy blue (#003366)

2. **modern_v2** (Green & Purple)
   - Tech companies, startups
   - Primary color: Emerald (#2ECC71)

3. **minimalist_v3** (Charcoal)
   - Clean, minimal aesthetic
   - Primary color: Charcoal (#2C3E50)

---

## 🔄 How It Works

```
1. User sends description via API
   │
2. Flask receives request
   │
3. Ollama Client formats prompt for LLM
   │
4. Llama 3.1:8b generates:
   - Presentation title
   - 5-8 slide titles
   - 3-5 bullet points per slide
   │
5. PPTX Generator creates:
   - Title slide
   - Content slides
   - Conclusion slide
   - Applies template styling
   │
6. File saved to outputs/
   │
7. Download URL returned to user
```

---

## ⚙️ Configuration

### Environment Variables (`.env`)
```bash
# LLM Model
OLLAMA_MODEL=llama3.1:8b
OLLAMA_BASE_URL=http://localhost:11434

# Flask Server
FLASK_ENV=development
FLASK_PORT=5000

# Application
OUTPUT_DIR=outputs
LOG_LEVEL=INFO
```

### Customization
- **Change template:** Modify `COLORS` dict in `pptx_generator.py`
- **Change model:** Set `OLLAMA_MODEL` to different model
- **Change port:** Modify `FLASK_PORT` in `.env`
- **Adjust LLM behavior:** Edit temperature/top_k in `ollama_client.py`

---

## 🚀 Deployment Options

### Option 1: Local Windows (Simplest)
- Development only
- No external access
- Perfect for testing
- **Time to setup:** 10 minutes

### Option 2: AWS EC2 + DuckDNS (Recommended)
- Accessible from anywhere
- Always-on server
- Domain name (yourdomain.duckdns.org)
- HTTPS with Let's Encrypt
- **Time to setup:** 30 minutes
- **Cost:** $7-10/month (or free tier if within 12 months)

→ Follow [SETUP_GUIDE.md](SETUP_GUIDE.md) for AWS deployment

---

## 📊 Performance

### Response Time
- **First request:** 15-30 seconds (model loading)
- **Subsequent requests:** 5-15 seconds
- **Bottleneck:** LLM inference (not network)

### File Size
- **Generated PPTX:** 200-400 KB
- **Ollama model:** 4.7 GB (downloaded once)

### Concurrent Users
- **Local:** 1-2 concurrent requests max
- **AWS (small instance):** 2-3 concurrent requests max
- **Multi-user:** Requires load balancer + multiple instances

---

## 🐛 Troubleshooting

### "Ollama connection refused"
```powershell
# Windows: Check if Ollama is running
Get-Process | where {$_.Name -like "*ollama*"}

# Ubuntu: Restart service
sudo systemctl restart ollama
```

### "Module not found" (Python)
```powershell
# Make sure venv is activated
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### "Port 5000 already in use"
```powershell
# Change port in .env
FLASK_PORT=5001

# Restart app with new port
```

### "Generation timeout"
- Check available RAM: `free -h`
- Check Ollama status: `curl http://localhost:11434/api/tags`
- Try smaller description
- Increase model timeout in `ollama_client.py`

→ More troubleshooting in [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 📦 Dependencies

### Python Packages
```
python-pptx==0.6.21          # Create PowerPoint files
requests==2.31.0              # HTTP requests to Ollama
flask==3.0.0                  # Web framework
ollama==0.1.6                 # Ollama client library
python-dotenv==1.0.0          # Load .env files
pydantic==2.5.0               # Data validation
```

### External Services
```
Ollama (local)                # LLM inference engine
Llama 3.1:8b                  # Language model (~4.7 GB)
```

### Optional (AWS)
```
nginx                         # Reverse proxy
Let's Encrypt                 # SSL certificates
DuckDNS                       # Dynamic DNS (free)
```

---

## 💡 Usage Examples

### Python
```python
import requests

response = requests.post(
    "http://localhost:5000/generate-pptx",
    json={"description": "Introduction to Data Science"}
)
print(response.json())
```

### JavaScript/Fetch
```javascript
const response = await fetch('http://localhost:5000/generate-pptx', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({description: "Web Development in 2024"})
});
const data = await response.json();
console.log(data.download_url);
```

### PowerShell
```powershell
$body = @{description="Cloud Computing"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:5000/generate-pptx" `
  -Method Post -ContentType "application/json" -Body $body
```

### cURL
```bash
curl -X POST http://localhost:5000/generate-pptx \
  -H "Content-Type: application/json" \
  -d '{"description":"AI and Machine Learning"}'
```

---

## 🔒 Security Considerations

### Local Development
- No authentication needed
- Only accessible on localhost
- Perfect for personal use

### Production Deployment
- Add API key authentication
- Enable HTTPS (included in AWS guide)
- Rate limiting (prevent abuse)
- Input validation (prevent injection)
- Firewall rules (restrict access)

→ See [ARCHITECTURE.md](ARCHITECTURE.md) for security implementation

---

## 📈 Next Steps

### Beginner (Windows)
1. Read [QUICKSTART_WINDOWS.md](QUICKSTART_WINDOWS.md)
2. Install Ollama
3. Run local application
4. Generate first PPTX

### Intermediate (Web API)
1. Read [API_REFERENCE.md](API_REFERENCE.md)
2. Integrate API into your application
3. Add custom styling

### Advanced (AWS Deployment)
1. Read [SETUP_GUIDE.md](SETUP_GUIDE.md)
2. Create AWS account
3. Deploy to EC2
4. Configure DuckDNS & HTTPS
5. Set up monitoring

---

## 📞 Support

### Documentation
- Quick Start: [QUICKSTART_WINDOWS.md](QUICKSTART_WINDOWS.md)
- Full Guide: [SETUP_GUIDE.md](SETUP_GUIDE.md)
- API Docs: [API_REFERENCE.md](API_REFERENCE.md)
- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

### Resources
- **Ollama:** https://github.com/ollama/ollama
- **Flask:** https://flask.palletsprojects.com
- **python-pptx:** https://python-pptx.readthedocs.io
- **AWS Free Tier:** https://aws.amazon.com/free
- **DuckDNS:** https://www.duckdns.org

---

## 📄 License

This project is provided as-is for educational and commercial use.

---

## 🎉 Getting Started Right Now

**Don't read all the docs!** Just do this:

```powershell
# 1. Install Ollama (5 min)
# → Download from https://ollama.ai

# 2. Pull model (10 min)
ollama pull llama3.1:8b

# 3. Setup Python (2 min)
cd c:\Users\itpan\ai-ppt-agent
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 4. Run in 2 terminals
# Terminal 1:
ollama serve

# Terminal 2:
python app.py

# 5. Test it!
# Open browser: http://localhost:5000/health
```

That's it! You're ready to generate presentations. 🚀

---

**Questions?** Check [ARCHITECTURE.md](ARCHITECTURE.md) for detailed troubleshooting.

