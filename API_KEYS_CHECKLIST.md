# API Keys & Credentials Checklist

Complete this checklist to gather all required credentials for KnowVA deployment.

---

## ✅ Completed (Already Have)

### Retell AI
- [x] **API Key**: `retell_api_key_c58e9eef342f635414a6a43a7cfb`
- [x] **Workspace ID**: `org_I9kjd4HODiRJODlq`
- [x] **Workspace Name**: manager@theknownetworkcorp.com's

**Where to use:** `.env` file
```env
RETELL_API_KEY=retell_api_key_c58e9eef342f635414a6a43a7cfb
RETELL_WORKSPACE_ID=org_I9kjd4HODiRJODlq
```

---

## 🔲 To Do (Need to Obtain)

### 1. OpenAI API Key ⚡ HIGH PRIORITY

**Status:** [ ] Not started [ ] In progress [ ] Complete

**Steps:**
1. Go to: https://platform.openai.com/api-keys
2. Sign up or login
3. Add payment method
4. Click "Create new secret key"
5. Name: `KnowVA Production`
6. Copy key (starts with `sk-proj-` or `sk-`)

**Where to use:**
```env
OPENAI_API_KEY=sk-proj-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
OPENAI_MODEL=gpt-4
```

**Cost:** ~$0.10-$0.30 per sales call

---

### 2. Retell AI Agent ID ⚡ HIGH PRIORITY

**Status:** [ ] Not started [ ] In progress [ ] Complete

**Steps:**
1. Go to: https://dashboard.retellai.com/agents
2. Login with: manager@theknownetworkcorp.com
3. Click "Create Agent"
4. Configure (see `docs/RETELL_AI_SETUP.md` for full settings)
5. Copy Agent ID after creation

**Where to use:**
```env
RETELL_AGENT_ID=agent_XXXXXXXXXXXXXXXX
```

**Recommended Settings:**
- Voice: ElevenLabs "Adam" or "Rachel"
- LLM: OpenAI GPT-4
- Latency: Low (< 1 second)

---

### 3. Airtable Credentials ⚡ HIGH PRIORITY

**Status:** [ ] Not started [ ] In progress [ ] Complete

**A. Developer API Key**
1. Go to: https://airtable.com/account
2. Scroll to "API" section
3. Click "Generate API key"
4. Copy key (starts with `key`)

**B. Base ID**
1. Go to: https://airtable.com/
2. Create base: "KnowVA CRM"
3. Open base, look at URL
4. Copy `appXXXXXXXXXXXXXX` from URL

**Where to use:**
```env
AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX
AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX
```

**Don't forget:** Create tables (see `AIRTABLE_SUMMARY.md`)

---

### 4. Twilio (SMS for No-Show Recovery) 🟡 MEDIUM PRIORITY

**Status:** [ ] Not started [ ] In progress [ ] Complete

**Steps:**
1. Go to: https://www.twilio.com/console
2. Sign up for account
3. Purchase phone number ($1/month)
4. Copy Account SID
5. Copy Auth Token

**Where to use:**
```env
TWILIO_ACCOUNT_SID=ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX
```

**Cost:** $1/month + $0.0075 per SMS

---

### 5. SendGrid (Email for No-Show Recovery) 🟡 MEDIUM PRIORITY

**Status:** [ ] Not started [ ] In progress [ ] Complete

**Steps:**
1. Go to: https://sendgrid.com/
2. Sign up (free tier: 100 emails/day)
3. Settings → API Keys
4. Create API Key
5. Verify sender email

**Where to use:**
```env
SENDGRID_API_KEY=SG.XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
SENDGRID_FROM_EMAIL=noreply@yourdomain.com
```

**Cost:** Free (up to 100 emails/day)

---

### 6. Retell AI Phone Number (Optional) 🔵 LOW PRIORITY

**Status:** [ ] Not started [ ] In progress [ ] Skip

**If using Retell's telephony:**
1. Go to: https://dashboard.retellai.com/phone-numbers
2. Click "Buy Number"
3. Select country and area code
4. Purchase ($2-5/month)
5. Assign to your agent

**Where to use:**
```env
RETELL_PHONE_NUMBER=+1XXXXXXXXXX
```

**Alternative:** Use your own SIP provider

---

### 7. Domain & VPS 🟢 INFRASTRUCTURE

**Status:** [ ] Not started [ ] In progress [ ] Complete

**Domain Name:**
- Register or use existing domain
- Point DNS to Hostinger VPS

**Hostinger VPS:**
- IP Address: __________________
- Root password: __________________

**Where to use:**
```env
DOMAIN_NAME=yourdomain.com
VPS_IP=your_vps_ip_address
```

---

## Summary Table

| Service | Priority | Status | Cost |
|---------|----------|--------|------|
| OpenAI API | ⚡ HIGH | [ ] | ~$0.30/call |
| Retell Agent ID | ⚡ HIGH | [ ] | Included |
| Airtable Key | ⚡ HIGH | [ ] | Free |
| Airtable Base ID | ⚡ HIGH | [ ] | Free |
| Twilio | 🟡 MEDIUM | [ ] | $1/mo + $0.0075/SMS |
| SendGrid | 🟡 MEDIUM | [ ] | Free (100/day) |
| Retell Phone | 🔵 LOW | [ ] | $2-5/month |
| Domain | 🟢 INFRA | [ ] | $10-15/year |
| VPS | 🟢 INFRA | [ ] | $10-50/month |

---

## Complete .env Template

Once you have all credentials, your `.env` file should look like this:

```env
# ============================================
# PostgreSQL Configuration
# ============================================
POSTGRES_PASSWORD=YourSecurePassword123!
POSTGRES_DB=knowva
POSTGRES_USER=knowva_user

# ============================================
# n8n Configuration
# ============================================
N8N_USER=admin
N8N_PASSWORD=YourN8nPassword123!
N8N_HOST=0.0.0.0
WEBHOOK_URL=http://your-vps-ip/webhook/

# ============================================
# AI Orchestration - OpenAI
# ============================================
OPENAI_API_KEY=sk-proj-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
OPENAI_MODEL=gpt-4

# ============================================
# Voice Engine - Retell AI
# ============================================
RETELL_API_KEY=retell_api_key_c58e9eef342f635414a6a43a7cfb
RETELL_WORKSPACE_ID=org_I9kjd4HODiRJODlq
RETELL_AGENT_ID=agent_XXXXXXXXXXXXXXXX
RETELL_PHONE_NUMBER=+1XXXXXXXXXX
RETELL_WEBHOOK_URL=https://yourdomain.com/api/webhook/retell

# ============================================
# CRM & Data Storage (Airtable)
# ============================================
AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX
AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX
AIRTABLE_LEADS_TABLE=Leads
AIRTABLE_CALLS_TABLE=Calls
AIRTABLE_RECOVERY_TABLE=Recovery Attempts
AIRTABLE_ANALYSIS_TABLE=Design Analysis

# ============================================
# Communication Services (No-Show Recovery)
# ============================================
TWILIO_ACCOUNT_SID=ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX

SENDGRID_API_KEY=SG.XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
SENDGRID_FROM_EMAIL=noreply@yourdomain.com

# ============================================
# Domain & Deployment
# ============================================
DOMAIN_NAME=yourdomain.com
VPS_IP=your_vps_ip_address
```

---

## Deployment Order

Once you have all HIGH PRIORITY items:

1. ✅ **Setup Airtable** → Create tables
2. ✅ **Create Retell Agent** → Get Agent ID
3. ✅ **Get OpenAI Key** → Enable AI orchestration
4. ✅ **Configure .env** → All credentials in one file
5. ✅ **Deploy to VPS** → Run `./deploy.sh`
6. ✅ **Configure Webhook** → Point Retell to your VPS
7. ✅ **Test Integration** → End-to-end test call

Then add MEDIUM priority (Twilio, SendGrid) for no-show recovery.

---

## Quick Links

- **OpenAI:** https://platform.openai.com/api-keys
- **Retell Dashboard:** https://dashboard.retellai.com/
- **Airtable Account:** https://airtable.com/account
- **Twilio Console:** https://www.twilio.com/console
- **SendGrid:** https://sendgrid.com/

---

## Need Help?

- **Retell Setup:** See `docs/RETELL_AI_SETUP.md`
- **Airtable Setup:** See `AIRTABLE_SUMMARY.md`
- **OpenAI + Retell:** See `OPENAI_RETELL_SETUP.md`
- **Full Deployment:** See `DEPLOYMENT.md`
- **Quick Start:** See `QUICKSTART.md`

---

**Track your progress and check off items as you complete them!** ✅
