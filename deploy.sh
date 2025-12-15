#!/bin/bash

###############################################################################
# KnowVA Hostinger VPS Deployment Script
# Run this script on your Hostinger VPS to deploy the entire stack
###############################################################################

set -e  # Exit on error

echo "========================================"
echo "KnowVA Hostinger VPS Deployment"
echo "========================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}Please run as root (use sudo)${NC}"
    exit 1
fi

echo -e "${GREEN}Step 1: Updating system packages...${NC}"
apt-get update
apt-get upgrade -y

echo -e "${GREEN}Step 2: Installing Docker...${NC}"
if ! command -v docker &> /dev/null; then
    # Install Docker
    apt-get install -y \
        ca-certificates \
        curl \
        gnupg \
        lsb-release

    # Add Docker's official GPG key
    mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg

    # Set up the repository
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

    # Install Docker Engine
    apt-get update
    apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

    echo -e "${GREEN}Docker installed successfully!${NC}"
else
    echo -e "${YELLOW}Docker already installed${NC}"
fi

echo -e "${GREEN}Step 3: Installing Docker Compose...${NC}"
if ! command -v docker-compose &> /dev/null; then
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    echo -e "${GREEN}Docker Compose installed successfully!${NC}"
else
    echo -e "${YELLOW}Docker Compose already installed${NC}"
fi

echo -e "${GREEN}Step 4: Setting up firewall...${NC}"
if command -v ufw &> /dev/null; then
    ufw allow 22/tcp      # SSH
    ufw allow 80/tcp      # HTTP
    ufw allow 443/tcp     # HTTPS
    ufw allow 5678/tcp    # n8n (temporary, will be proxied)
    ufw allow 8000/tcp    # Python agents (temporary, will be proxied)
    ufw --force enable
    echo -e "${GREEN}Firewall configured${NC}"
fi

echo -e "${GREEN}Step 5: Creating directory structure...${NC}"
mkdir -p /opt/knowva
mkdir -p /opt/knowva/logs
mkdir -p /opt/knowva/data
mkdir -p /opt/knowva/backups

echo -e "${GREEN}Step 6: Checking environment file...${NC}"
if [ ! -f ".env" ]; then
    echo -e "${RED}ERROR: .env file not found!${NC}"
    echo "Please create a .env file with required variables."
    echo "See .env.example for reference."
    exit 1
fi

echo -e "${GREEN}Step 7: Starting Docker containers...${NC}"
docker-compose down 2>/dev/null || true
docker-compose up -d

echo -e "${GREEN}Step 8: Waiting for services to start...${NC}"
sleep 10

echo -e "${GREEN}Step 9: Checking service health...${NC}"
docker-compose ps

echo ""
echo -e "${GREEN}========================================"
echo "Deployment Complete!"
echo "========================================${NC}"
echo ""
echo "Services are now running:"
echo "  - PostgreSQL: localhost:5432"
echo "  - n8n: http://YOUR_VPS_IP/n8n/"
echo "  - Python Agents API: http://YOUR_VPS_IP/api/"
echo "  - Nginx: http://YOUR_VPS_IP/"
echo ""
echo "Next steps:"
echo "  1. Configure your domain DNS to point to this VPS"
echo "  2. Set up SSL certificate (see docs/SSL_SETUP.md)"
echo "  3. Import n8n workflows from /n8n-workflows/"
echo "  4. Test the API endpoints"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f [service-name]"
echo ""
echo "To stop services:"
echo "  docker-compose down"
echo ""
