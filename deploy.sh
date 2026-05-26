#!/bin/bash
# Deployment script for AWS EC2 Ubuntu

set -e

echo "=========================================="
echo "AI PPTX Agent - AWS EC2 Deployment"
echo "=========================================="

# Update system
echo "[1/7] Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y
sudo apt-get install -y build-essential curl wget git

# Install Python
echo "[2/7] Installing Python 3.11..."
sudo apt-get install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Install Ollama
echo "[3/7] Installing Ollama..."
curl https://ollama.ai/install.sh | sh || echo "Ollama install script failed, may already be installed"

# Create app directory
echo "[4/7] Setting up application directory..."
cd /home/ubuntu
if [ ! -d "ai-ppt-agent" ]; then
    git clone https://github.com/yourusername/ai-ppt-agent.git
fi
cd ai-ppt-agent

# Setup Python virtual environment
echo "[5/7] Setting up Python virtual environment..."
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# Pull Ollama model (in background)
echo "[6/7] Pulling Ollama Llama 3.1:8b (this may take 5-10 minutes)..."
nohup ollama pull llama3.1:8b > /tmp/ollama_pull.log 2>&1 &
echo "Model download started in background. Check progress with: tail -f /tmp/ollama_pull.log"

# Setup systemd services
echo "[7/7] Setting up systemd services..."
cat > /tmp/ollama.service << 'EOF'
[Unit]
Description=Ollama Service
After=network.target

[Service]
Type=simple
User=ubuntu
ExecStart=/usr/local/bin/ollama serve
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

cat > /tmp/ppt-agent.service << 'EOF'
[Unit]
Description=AI PPTX Agent Service
After=network.target ollama.service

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
EOF

sudo mv /tmp/ollama.service /etc/systemd/system/
sudo mv /tmp/ppt-agent.service /etc/systemd/system/
sudo systemctl daemon-reload

# Enable services (don't start yet - wait for model to finish downloading)
sudo systemctl enable ollama.service
sudo systemctl enable ppt-agent.service

echo ""
echo "=========================================="
echo "✓ Deployment setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Wait for Ollama model to finish downloading:"
echo "   tail -f /tmp/ollama_pull.log"
echo ""
echo "2. Start services:"
echo "   sudo systemctl start ollama"
echo "   sudo systemctl start ppt-agent"
echo ""
echo "3. Check service status:"
echo "   sudo systemctl status ollama"
echo "   sudo systemctl status ppt-agent"
echo ""
echo "4. View logs:"
echo "   sudo journalctl -u ppt-agent -f"
echo ""
