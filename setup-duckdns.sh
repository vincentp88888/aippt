#!/bin/bash
# Setup DuckDNS updater on AWS EC2

DOMAIN="yourdomain"
TOKEN="your_duckdns_token_here"

echo "Setting up DuckDNS for domain: $DOMAIN"

# Create duckdns directory
mkdir -p ~/.duckdns

# Create update script
cat > ~/.duckdns/duck.sh << EOF
#!/bin/bash
curl "https://www.duckdns.org/update?domains=${DOMAIN}&token=${TOKEN}&ip=" > /dev/null 2>&1
EOF

chmod 700 ~/.duckdns/duck.sh

# Test the script
echo "Testing DuckDNS update..."
~/.duckdns/duck.sh

# Add to crontab (run every 5 minutes)
(crontab -l 2>/dev/null; echo "*/5 * * * * ~/.duckdns/duck.sh >/dev/null 2>&1") | crontab -

echo "✓ DuckDNS configured!"
echo "IP will be updated automatically every 5 minutes"
