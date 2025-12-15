# KnowVA Quick Start Guide

Get KnowVA running on Hostinger VPS in 15 minutes.

## Prerequisites Checklist

- [ ] Hostinger VPS (Ubuntu 20.04/22.04, 2GB+ RAM)
- [ ] Domain name configured
- [ ] Gemini API key ([Get it here](https://ai.google.dev/))
- [ ] Retell AI account ([Sign up](https://retellai.com/))
- [ ] Airtable account ([Sign up](https://airtable.com/))

## 5-Step Deployment

### Step 1: SSH into VPS (2 min)

```bash
ssh root@your-vps-ip
```

### Step 2: Upload Files (3 min)

**Option A - From local machine:**
```bash
# On your Windows machine
scp -r C:\Users\Arto\Desktop\KNOWVAI root@your-vps-ip:/opt/knowva
```

**Option B - Using Git:**
```bash
cd /opt
git clone https://github.com/yourusername/knowva.git
cd knowva
```

### Step 3: Configure Environment (5 min)

```bash
cd /opt/knowva
cp .env.example .env
nano .env
```

**Minimum required fields:**
```env
POSTGRES_PASSWORD=YourSecurePassword123
N8N_USER=admin
N8N_PASSWORD=YourN8nPassword123
GEMINI_API_KEY=your_gemini_key_here
RETELL_API_KEY=your_retell_key_here
AIRTABLE_API_KEY=your_airtable_key_here
DOMAIN_NAME=yourdomain.com
VPS_IP=your_vps_ip
```

Save: `Ctrl+X`, then `Y`, then `Enter`

### Step 4: Deploy (3 min)

```bash
chmod +x deploy.sh
sudo ./deploy.sh
```

The script will automatically:
- Install Docker & Docker Compose
- Configure firewall
- Start all services

### Step 5: Verify (2 min)

```bash
# Check services
docker-compose ps

# Test API
curl http://localhost/health
```

## Access Your Services

- **n8n Dashboard**: `http://your-vps-ip/n8n/`
- **API Health**: `http://your-vps-ip/api/health`
- **Main Proxy**: `http://your-vps-ip/`

## Configure DNS (Optional but Recommended)

In Hostinger DNS settings:

```
A Record: @ → YOUR_VPS_IP
A Record: www → YOUR_VPS_IP
A Record: api → YOUR_VPS_IP
```

## Enable SSL/HTTPS (Recommended)

```bash
apt-get install -y certbot python3-certbot-nginx
certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

## Import n8n Workflows

1. Go to `http://your-vps-ip/n8n/`
2. Login with N8N_USER and N8N_PASSWORD from `.env`
3. **Workflows** → **Import from File**
4. Import files from `/n8n-workflows/` directory

## Test Your First Lead

```bash
curl -X POST http://your-vps-ip/api/leads \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "company_name": "Test Company",
    "website_url": "https://example.com",
    "phone": "+1234567890",
    "intent": "website_redesign"
  }'
```

## Common Commands

```bash
# View logs
docker-compose logs -f

# Restart services
docker-compose restart

# Stop everything
docker-compose down

# Start everything
docker-compose up -d
```

## Troubleshooting

**Services won't start?**
```bash
docker-compose logs
```

**Can't access n8n?**
```bash
# Check if nginx is running
docker-compose ps nginx
docker-compose restart nginx
```

**Database issues?**
```bash
docker-compose logs postgres
docker-compose restart postgres
```

## What's Next?

1. **Deploy Frontend**: See `knowva---voice-ai-intelligence/README.md`
2. **Configure Retell AI**: Set webhook to `https://yourdomain.com/api/webhook/retell`
3. **Set up Airtable**: Create "KnowVA CRM" base with Leads, Calls, Recovery tables
4. **Activate Workflows**: Enable all n8n workflows
5. **Monitor Performance**: Check logs regularly

## Need Help?

- Check `DEPLOYMENT.md` for detailed instructions
- Review logs: `docker-compose logs -f [service-name]`
- Verify `.env` configuration
- Ensure all API keys are valid

## Architecture at a Glance

```
User → Vercel Frontend → Hostinger VPS → Docker Stack
                              ↓
                    ┌─────────┴─────────┐
                    │                   │
                  n8n → Python Agents → PostgreSQL
                    │                   │
                    └─────────┬─────────┘
                              ↓
                    External APIs (Gemini, Retell, Airtable)
```

You're all set! KnowVA is now running on your Hostinger VPS.
