# Quick Start Guide - Windows 11

## Prerequisites Checklist
- [ ] Windows 11 installed
- [ ] Python 3.8+ installed
- [ ] Git installed
- [ ] Ollama downloaded and installed

---

## Step 1: Download and Start Ollama

### Option A: Automatic Installation
1. Download from: https://ollama.ai
2. Run installer and follow prompts
3. Launch Ollama from Start Menu or system tray

### Option B: Manual Installation
```powershell
# Using Chocolatey
choco install ollama

# Or download from https://ollama.ai
```

### Verify Ollama is Running
```powershell
# Open PowerShell and test
curl http://localhost:11434/api/tags
```

---

## Step 2: Pull Llama 3.1:8b Model

**IMPORTANT: Do this ONCE. It will download ~4.7GB**

```powershell
# Open PowerShell (as any user)
ollama pull llama3.1:8b

# This will take 10-15 minutes. You'll see:
# pulling manifest
# pulling 08a013f69b00... 25% ▕████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 1.3 GB/5.2 GB
# ...
# success
```

Verify the model was downloaded:
```powershell
ollama list
# Output should show: llama3.1:8b
```

---

## Step 3: Setup Python Project

### 3A: Clone or Navigate to Project
```powershell
cd c:\Users\itpan\ai-ppt-agent
```

### 3B: Create Virtual Environment
```powershell
# Create venv
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# If you get an error about execution policy:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then try activate again
```

After activation, your PowerShell prompt should show `(venv)` prefix.

### 3C: Install Dependencies
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- python-pptx (PPTX creation)
- requests (HTTP calls)
- flask (web server)
- ollama (LLM integration)
- And others

---

## Step 4: Run the Application

### Terminal 1: Start Ollama (Keep Running)
```powershell
ollama serve
# Output: Listening on 127.0.0.1:11434
```

Leave this open!

### Terminal 2: Start Flask App (New PowerShell Window)
```powershell
cd c:\Users\itpan\ai-ppt-agent
.\venv\Scripts\Activate.ps1
python app.py

# Output:
# WARNING in werkzeug: Running on http://0.0.0.0:5000
# Press CTRL+C to quit
```

---

## Step 5: Test the Application

### Test 1: Health Check
```powershell
# Terminal 3: New PowerShell
curl http://localhost:5000/health

# Expected output:
# {"ollama":"connected","output_dir":true,"status":"healthy"}
```

### Test 2: Generate PPTX

**Using PowerShell:**
```powershell
$body = @{
    description = "Create a presentation about machine learning basics with sections on supervised learning, unsupervised learning, and neural networks"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://localhost:5000/generate-pptx" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body

$response.Content | ConvertFrom-Json
```

**Using Python (easier):**
```powershell
# In Terminal 3
python

# Then in Python:
import requests
response = requests.post(
    "http://localhost:5000/generate-pptx",
    json={"description": "Create a presentation about Python programming basics"}
)
print(response.json())
```

**Expected output:**
```json
{
    "success": true,
    "filename": "presentation_20240526_120000.pptx",
    "download_url": "/download/presentation_20240526_120000.pptx",
    "slide_count": 7
}
```

### Test 3: Download Generated PPTX
```powershell
# Replace filename with your actual filename
curl -O http://localhost:5000/download/presentation_20240526_120000.pptx

# File will be in current directory
```

---

## Step 6: View Generated Files

All presentations are saved to: `c:\Users\itpan\ai-ppt-agent\outputs\`

Open in PowerPoint and verify the content!

---

## Troubleshooting

### Problem: "Ollama service not available"
**Solution:** Make sure Ollama is running in Terminal 1
```powershell
ollama serve
```

### Problem: "Module 'ollama' not found"
**Solution:** Install packages again
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Problem: Port 5000 already in use
**Solution:** Change port in `.env` file
```
FLASK_PORT=5001
```

### Problem: Model download very slow
**Solution:** This is normal. Check progress:
```powershell
# Check download status
ollama list
```

### Problem: Generated PPTX has weird content
**Solution:** This might be Ollama response. Try different description or check `.env`:
```
OLLAMA_MODEL=llama3.1:8b
OLLAMA_BASE_URL=http://localhost:11434
```

---

## Next Steps After Testing

1. **Modify templates:** Edit `pptx_generator.py` colors/styles
2. **Add to startup:** Schedule `ollama serve` to run on boot
3. **Create web UI:** Use Flask templates for browser interface
4. **Deploy to AWS:** Follow SETUP_GUIDE.md Phase 2

---

## Keyboard Shortcuts
- `Ctrl+C`: Stop Flask server
- `Ctrl+C` in Ollama: Stop server
- `Ctrl+L`: Clear PowerShell screen

---

## Support
- Ollama docs: https://github.com/ollama/ollama
- Flask docs: https://flask.palletsprojects.com
- python-pptx docs: https://python-pptx.readthedocs.io
