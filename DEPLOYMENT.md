# KnowVA Hostinger VPS Deployment Guide

Complete deployment guide for setting up KnowVA Voice AI platform on Hostinger VPS.

## Prerequisites

1. **Hostinger VPS Account** with:
   - Ubuntu 20.04 or 22.04 LTS
   - Minimum 2GB RAM (4GB recommended)
   - 20GB SSD storage
   - Root access

2. **Required API Keys**:
   - Google Gemini API key
   - Retell AI API key and agent ID
   - Airtable API key and base ID
   - Twilio account (for SMS)
   - SendGrid API key (for email)

3. **Domain Configuration**:
   - Domain name registered (can use Hostinger)
   - Access to DNS settings

## Step 1: Access Your Hostinger VPS

```bash
# SSH into your VPS
ssh root@your-vps-ip-address

# Update system
apt-get update && apt-get upgrade -y
```

## Step 2: Upload KnowVA Files

### Option A: Using Git (Recommended)

```bash
# Install git if not present
apt-get install -y git

# Clone or upload your repository
cd /opt
git clone https://github.com/yourusername/knowva.git knowva
cd knowva
```

### Option B: Using SCP from Local Machine

```bash
# From your local machine (Windows)
scp -r C:\Users\Arto\Desktop\KNOWVAI root@your-vps-ip:/opt/knowva
```

## Step 3: Configure Environment Variables

```bash
cd /opt/knowva

# Copy the example environment file
cp .env.example .env

# Edit with your actual values
nano .env
```

Fill in all required values:
- Database passwords
- API keys (Gemini, Retell, Airtable)
- Twilio credentials
- SendGrid API key
- Your domain name and VPS IP

**Press Ctrl+X, then Y, then Enter to save**

## Step 4: Run Deployment Script

```bash
# Make the script executable
chmod +x deploy.sh

# Run deployment (this will install Docker, Docker Compose, and start services)
sudo ./deploy.sh
```

This script will:
- Install Docker and Docker Compose
- Configure firewall
- Create necessary directories
- Start all services (PostgreSQL, n8n, Python Agents, Nginx)

## Step 5: Verify Services

```bash
# Check if all containers are running
docker-compose ps

# You should see:
# - knowva-postgres (healthy)
# - knowva-n8n (running)
# - knowva-agents (running)
# - knowva-nginx (running)

# View logs if needed
docker-compose logs -f
```

## Step 6: Configure DNS

1. Go to your **Hostinger DNS Management**
2. Add/Update A records:

```
Type: A
Name: @
Value: YOUR_VPS_IP
TTL: 14400

Type: A
Name: www
Value: YOUR_VPS_IP
TTL: 14400

Type: A
Name: api
Value: YOUR_VPS_IP
TTL: 14400
```

Wait 10-30 minutes for DNS propagation.

## Step 7: Set Up SSL (HTTPS)

```bash
# Install Certbot
apt-get install -y certbot python3-certbot-nginx

# Get SSL certificate
certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Test auto-renewal
certbot renew --dry-run
```

## Step 8: Access n8n and Import Workflows

1. Navigate to: `http://your-domain.com/n8n/`
2. Login with credentials from `.env` file (N8N_USER and N8N_PASSWORD)
3. Go to **Workflows** → **Import from File**
4. Import workflows from `/n8n-workflows/` directory:
   - Lead processing workflow
   - No-show recovery workflow
   - Voice call orchestration workflow

## Step 9: Configure Retell AI

1. Go to [Retell AI Dashboard](https://retellai.com/dashboard)
2. Create a new agent with:
   - Voice: Choose natural-sounding voice
   - Webhook URL: `https://yourdomain.com/api/webhook/retell`
3. Copy the Agent ID to your `.env` file

## Step 10: Set Up Airtable CRM

1. Go to [Airtable](https://airtable.com)
2. Create a new base called "KnowVA CRM"
3. Create tables:
   - **Leads** (Email, Company, Website, Phone, Status, Lead Score)
   - **Calls** (Call ID, Lead, Transcript, Sentiment, Date)
   - **Recovery Attempts** (Lead, Attempt Number, Channel, Response)
4. Get your Base ID and API key
5. Update `.env` file

## Step 11: Test the System

### Test API Health
```bash
curl http://your-domain.com/health
# Should return: healthy
```

### Test Python Agents API
```bash
curl http://your-domain.com/api/health
# Should return JSON with status: healthy
```

### Test Lead Creation
```bash
curl -X POST http://your-domain.com/api/leads \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "company_name": "Test Company",
    "website_url": "https://example.com",
    "phone": "+1234567890"
  }'
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Hostinger VPS                        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐             │
│  │  Nginx   │  │   n8n    │  │ Python   │             │
│  │  :80/443 │→ │  :5678   │→ │ Agents   │             │
│  └──────────┘  └──────────┘  │  :8000   │             │
│                               └──────────┘             │
│                                    ↓                   │
│                               ┌──────────┐             │
│                               │PostgreSQL│             │
│                               │  :5432   │             │
│                               └──────────┘             │
│                                                         │
└─────────────────────────────────────────────────────────┘
         ↓                 ↓                   ↓
    ┌─────────┐      ┌─────────┐        ┌─────────┐
    │ Gemini  │      │ Retell  │        │Airtable │
    │   AI    │      │   AI    │        │   CRM   │
    └─────────┘      └─────────┘        └─────────┘
```

## Maintenance Commands

### View Logs
```bash
docker-compose logs -f [service-name]
# Examples:
docker-compose logs -f python-agents
docker-compose logs -f n8n
```

### Restart Services
```bash
docker-compose restart [service-name]
# Or restart all:
docker-compose restart
```

### Stop Services
```bash
docker-compose down
```

### Start Services
```bash
docker-compose up -d
```

### Update Application
```bash
cd /opt/knowva
git pull
docker-compose down
docker-compose up -d --build
```

### Backup Database
```bash
docker exec knowva-postgres pg_dump -U knowva_user knowva > backup_$(date +%Y%m%d).sql
```

### Restore Database
```bash
cat backup_20241214.sql | docker exec -i knowva-postgres psql -U knowva_user -d knowva
```

## Troubleshooting

### Service Won't Start
```bash
# Check logs
docker-compose logs [service-name]

# Check if port is in use
netstat -tulpn | grep :80
netstat -tulpn | grep :5678
```

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Test connection
docker exec -it knowva-postgres psql -U knowva_user -d knowva
```

### n8n Can't Be Accessed
```bash
# Check nginx configuration
docker-compose logs nginx

# Restart nginx
docker-compose restart nginx
```

## Security Best Practices

1. **Change Default Passwords**: Update all passwords in `.env`
2. **Enable Firewall**: Ensure UFW is enabled
3. **Regular Updates**: Keep system and Docker images updated
4. **SSL Certificate**: Always use HTTPS in production
5. **Backup Regularly**: Set up automated backups
6. **Monitor Logs**: Check logs regularly for suspicious activity

## Support

For issues or questions:
- Check logs: `docker-compose logs -f`
- Review this guide
- Check service status: `docker-compose ps`

## Next Steps

1. Deploy Vercel frontend (see `knowva---voice-ai-intelligence/README.md`)
2. Connect frontend to VPS API endpoints
3. Import and activate n8n workflows
4. Test end-to-end lead processing
5. Monitor system performance
