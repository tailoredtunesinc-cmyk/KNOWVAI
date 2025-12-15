# KnowVA Setup Checklist

Complete this checklist to ensure successful deployment of KnowVA on Hostinger VPS.

## Pre-Deployment Checklist

### 1. Hostinger VPS Setup
- [ ] VPS instance created (Ubuntu 20.04/22.04)
- [ ] Minimum 2GB RAM, 20GB storage
- [ ] Root SSH access configured
- [ ] VPS IP address noted: `___________________`

### 2. Domain Configuration
- [ ] Domain name registered: `___________________`
- [ ] DNS access confirmed (Hostinger DNS panel)
- [ ] SSL certificate plan (Let's Encrypt recommended)

### 3. API Keys & Accounts

#### Google Gemini
- [ ] Account created at https://ai.google.dev/
- [ ] API key generated: `___________________`
- [ ] Free tier limits understood (60 requests/minute)

#### Retell AI
- [ ] Account created at https://retellai.com/
- [ ] API key obtained: `___________________`
- [ ] Agent created
- [ ] Agent ID copied: `___________________`
- [ ] Phone number configured: `___________________`

#### Airtable
- [ ] Account created at https://airtable.com/
- [ ] Personal access token created: `___________________`
- [ ] Base created: "KnowVA CRM"
- [ ] Base ID copied: `___________________`
- [ ] Tables created: Leads, Calls, Recovery Attempts

#### Twilio (for SMS)
- [ ] Account created at https://www.twilio.com/
- [ ] Account SID: `___________________`
- [ ] Auth Token: `___________________`
- [ ] Phone number purchased: `___________________`

#### SendGrid (for Email)
- [ ] Account created at https://sendgrid.com/
- [ ] API key generated: `___________________`
- [ ] Sender email verified: `___________________`

## Deployment Checklist

### 4. File Upload
- [ ] Files uploaded to VPS at `/opt/knowva`
- [ ] All directories present (execution, n8n-workflows, nginx, knowva---voice-ai-intelligence)
- [ ] deploy.sh script is executable

### 5. Environment Configuration
- [ ] `.env` file created from `.env.example`
- [ ] All required fields filled in `.env`:
  - [ ] POSTGRES_PASSWORD
  - [ ] N8N_USER
  - [ ] N8N_PASSWORD
  - [ ] GEMINI_API_KEY
  - [ ] RETELL_API_KEY
  - [ ] RETELL_AGENT_ID
  - [ ] RETELL_PHONE_NUMBER
  - [ ] AIRTABLE_API_KEY
  - [ ] AIRTABLE_BASE_ID
  - [ ] TWILIO_ACCOUNT_SID
  - [ ] TWILIO_AUTH_TOKEN
  - [ ] TWILIO_PHONE_NUMBER
  - [ ] SENDGRID_API_KEY
  - [ ] SENDGRID_FROM_EMAIL
  - [ ] DOMAIN_NAME
  - [ ] VPS_IP

### 6. Deployment Execution
- [ ] SSH connected to VPS
- [ ] Deployment script run: `sudo ./deploy.sh`
- [ ] Docker installed successfully
- [ ] Docker Compose installed successfully
- [ ] Firewall configured (ports 22, 80, 443, 5678, 8000)
- [ ] All containers started

### 7. Service Verification
- [ ] All containers running: `docker-compose ps`
  - [ ] knowva-postgres (healthy)
  - [ ] knowva-n8n (running)
  - [ ] knowva-agents (running)
  - [ ] knowva-nginx (running)
- [ ] Health endpoint responds: `curl http://localhost/health`
- [ ] API health check: `curl http://localhost/api/health`

### 8. DNS Configuration
- [ ] A record created: `@` → VPS_IP
- [ ] A record created: `www` → VPS_IP
- [ ] A record created: `api` → VPS_IP
- [ ] DNS propagation verified (10-30 minutes)

### 9. SSL/HTTPS Setup
- [ ] Certbot installed
- [ ] SSL certificate obtained for domain
- [ ] HTTPS working: `https://yourdomain.com/health`
- [ ] Auto-renewal tested: `certbot renew --dry-run`

### 10. n8n Configuration
- [ ] Accessed n8n at: `https://yourdomain.com/n8n/`
- [ ] Logged in with N8N_USER and N8N_PASSWORD
- [ ] Workflows imported:
  - [ ] Lead processing workflow
  - [ ] No-show recovery workflow
  - [ ] Voice call orchestration workflow
- [ ] Environment variables configured in n8n
- [ ] Workflows activated

### 11. Retell AI Webhook
- [ ] Webhook URL set in Retell dashboard
- [ ] URL: `https://yourdomain.com/api/webhook/retell`
- [ ] Webhook test successful

### 12. Airtable Setup
- [ ] Base "KnowVA CRM" created
- [ ] Table: **Leads**
  - [ ] Fields: Email, Company, Website, Phone, Status, Lead Score, Created At
- [ ] Table: **Calls**
  - [ ] Fields: Call ID, Lead (linked), Transcript, Sentiment, Date
- [ ] Table: **Recovery Attempts**
  - [ ] Fields: Lead (linked), Attempt Number, Channel, Response, Sent At
- [ ] API key and Base ID verified in `.env`

## Post-Deployment Checklist

### 13. Frontend Deployment (Vercel)
- [ ] Navigate to: `cd knowva---voice-ai-intelligence`
- [ ] Dependencies installed: `npm install`
- [ ] Environment variables set in Vercel:
  - [ ] GEMINI_API_KEY
  - [ ] VITE_API_URL (VPS API endpoint)
- [ ] Deployed: `vercel deploy --prod`
- [ ] Frontend accessible at Vercel URL

### 14. Integration Testing
- [ ] Test lead creation via API:
  ```bash
  curl -X POST https://yourdomain.com/api/leads \
    -H "Content-Type: application/json" \
    -d '{"email":"test@example.com","company_name":"Test","website_url":"https://example.com","phone":"+1234567890"}'
  ```
- [ ] Response successful (status 200)
- [ ] Lead appears in Airtable
- [ ] Lead enrichment triggered
- [ ] Design analysis completed
- [ ] Results stored in PostgreSQL

### 15. Voice Call Testing
- [ ] Test call initiation endpoint
- [ ] Call successfully connected
- [ ] Transcript captured
- [ ] Data logged to PostgreSQL and Airtable

### 16. No-Show Recovery Testing
- [ ] Simulate failed call
- [ ] SMS sent (Attempt 1)
- [ ] Email sent (Attempt 2)
- [ ] Follow-up call scheduled (Attempt 3)
- [ ] Recovery attempts logged

### 17. Monitoring Setup
- [ ] Log monitoring strategy defined
- [ ] Backup schedule configured
- [ ] Health check monitoring (optional: UptimeRobot)

## Security Checklist

### 18. Security Hardening
- [ ] All passwords are strong and unique
- [ ] `.env` file NOT committed to Git
- [ ] Firewall (UFW) enabled and configured
- [ ] SSH key authentication enabled (password auth disabled)
- [ ] Fail2ban installed (optional but recommended)
- [ ] Regular updates scheduled: `apt-get update && apt-get upgrade`

### 19. Backup Configuration
- [ ] Database backup script tested
- [ ] Backup location defined: `/opt/knowva/backups/`
- [ ] Automated backup cron job (optional):
  ```bash
  0 2 * * * docker exec knowva-postgres pg_dump -U knowva_user knowva > /opt/knowva/backups/backup_$(date +\%Y\%m\%d).sql
  ```

## Final Verification

### 20. End-to-End Test
- [ ] Submit lead via frontend
- [ ] Verify webhook received by n8n
- [ ] Confirm enrichment completed
- [ ] Check design analysis results
- [ ] Verify Gemini pitch generation
- [ ] Test voice call initiation
- [ ] Confirm transcript capture
- [ ] Verify no-show recovery sequence
- [ ] Check all data in Airtable and PostgreSQL

### 21. Documentation Review
- [ ] README.md reviewed
- [ ] DEPLOYMENT.md reviewed
- [ ] QUICKSTART.md reviewed
- [ ] Team members briefed on architecture
- [ ] API endpoints documented
- [ ] Troubleshooting guide accessible

## Maintenance Plan

### 22. Ongoing Operations
- [ ] Log review schedule: `___________________`
- [ ] Backup verification schedule: `___________________`
- [ ] Security update schedule: `___________________`
- [ ] Performance monitoring plan: `___________________`
- [ ] Incident response plan documented

---

## Notes & Issues

Use this space to document any issues encountered during setup:

```
Issue 1: _______________________________________________________________
Resolution: ____________________________________________________________

Issue 2: _______________________________________________________________
Resolution: ____________________________________________________________

Issue 3: _______________________________________________________________
Resolution: ____________________________________________________________
```

---

## Completion Sign-Off

- **Deployed by**: ___________________
- **Date**: ___________________
- **VPS IP**: ___________________
- **Domain**: ___________________
- **All tests passed**: [ ] Yes [ ] No
- **Production ready**: [ ] Yes [ ] No

---

**Congratulations!** Your KnowVA Voice AI platform is now fully operational.
