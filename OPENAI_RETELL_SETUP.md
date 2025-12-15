# KnowVA Setup: OpenAI + Retell AI Configuration

Quick reference for switching from Gemini to OpenAI and configuring your Retell AI integration.

---

## What Changed

### ✅ Replaced: Gemini → OpenAI

**Why?**
- More flexible and widely supported
- Better integration with Retell AI
- Superior reasoning for sales conversations

**What was updated:**
- ✅ `.env.example` - Updated API key requirements
- ✅ `execution/requirements.txt` - Replaced `google-generativeai` with `openai`
- ✅ `execution/openai_service.py` - NEW: Complete OpenAI orchestration service
- ✅ Sales pitch generation using GPT-4
- ✅ Objection analysis
- ✅ Follow-up message generation

---

## Your Credentials

### Retell AI (Already Configured)

```env
RETELL_API_KEY=retell_api_key_c58e9eef342f635414a6a43a7cfb
RETELL_WORKSPACE_ID=org_I9kjd4HODiRJODlq
```

**Workspace:** manager@theknownetworkcorp.com's

**What you still need:**
1. Create agent at https://dashboard.retellai.com/agents
2. Copy Agent ID → add to `.env` as `RETELL_AGENT_ID`
3. (Optional) Purchase phone number
4. Configure webhook URL

---

## Step 1: Get OpenAI API Key (5 minutes)

### A. Create OpenAI Account

1. Go to: **https://platform.openai.com/signup**
2. Sign up or login
3. Add payment method (required for API access)

### B. Generate API Key

1. Navigate to: **https://platform.openai.com/api-keys**
2. Click **Create new secret key**
3. Name it: `KnowVA Production`
4. **Copy the key immediately** (starts with `sk-proj-`)

### C. Add to Environment

```env
OPENAI_API_KEY=sk-proj-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
OPENAI_MODEL=gpt-4  # or gpt-4-turbo for faster responses
```

**Pricing:**
- GPT-4: $0.03 per 1K input tokens, $0.06 per 1K output tokens
- GPT-4-Turbo: $0.01 per 1K input tokens, $0.03 per 1K output tokens
- Estimated cost per sales call: $0.10 - $0.30

---

## Step 2: Configure Retell AI Agent (10 minutes)

### A. Create Agent

1. Go to: **https://dashboard.retellai.com/agents**
2. Click **Create Agent**
3. Use settings from `docs/RETELL_AI_SETUP.md` (complete guide)

**Quick Config:**
```
Name: KnowVA Sales Agent
Type: Prompt-based Agent
LLM: OpenAI GPT-4
Voice: ElevenLabs "Adam" (male) or "Rachel" (female)
Response Latency: Low (< 1 second)
```

### B. Copy Agent ID

After creating, copy the Agent ID:
```
Format: agent_XXXXXXXXXXXXXXXX
```

Add to `.env`:
```env
RETELL_AGENT_ID=agent_XXXXXXXXXXXXXXXX
```

### C. Configure Webhook

**Webhook URL:**
```
https://yourdomain.com/api/webhook/retell
```

**Events:**
- [x] call_started
- [x] call_ended  
- [x] call_analyzed

---

## Complete .env Configuration

```env
# ============================================
# AI Orchestration - OpenAI
# ============================================
OPENAI_API_KEY=sk-proj-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
OPENAI_MODEL=gpt-4

# ============================================
# Voice Engine - Retell AI
# ============================================
# Your existing credentials
RETELL_API_KEY=retell_api_key_c58e9eef342f635414a6a43a7cfb
RETELL_WORKSPACE_ID=org_I9kjd4HODiRJODlq

# Create agent and add ID here
RETELL_AGENT_ID=agent_XXXXXXXXXXXXXXXX

# Optional: Purchase phone number
RETELL_PHONE_NUMBER=+1XXXXXXXXXX

# Webhook (auto-configured after deployment)
RETELL_WEBHOOK_URL=https://yourdomain.com/api/webhook/retell

# ============================================
# CRM & Data Storage (Airtable)
# ============================================
AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX
AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX

# ============================================
# Communication (No-Show Recovery)
# ============================================
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890

SENDGRID_API_KEY=your_sendgrid_api_key_here
SENDGRID_FROM_EMAIL=noreply@yourdomain.com

# ============================================
# VPS Configuration
# ============================================
POSTGRES_PASSWORD=your_secure_postgres_password_here
N8N_USER=admin
N8N_PASSWORD=your_secure_n8n_password_here
DOMAIN_NAME=yourdomain.com
VPS_IP=your_vps_ip_address
```

---

## How OpenAI Powers KnowVA

### 1. Sales Pitch Generation

**Input:**
- Lead data (company, website, intent)
- Website enrichment (tech stack, business signals)
- Design analysis (pain points, performance)

**OpenAI Process:**
- Applies 70/30 rule (70% pain points, 30% design)
- References specific website insights
- Maintains consultative, high-ticket positioning
- Generates 90-second conversational pitch

**Output:**
- Personalized sales script for Retell AI agent

### 2. Objection Analysis

**Input:**
- Call transcript
- Specific objection text

**OpenAI Process:**
- Classifies objection type (price, timing, authority, need)
- Determines severity (1-3)
- Recommends response strategy

**Output:**
- Next action (continue, nurture, qualify, disqualify)

### 3. Follow-up Generation

**Input:**
- Lead data
- Call summary
- Channel (SMS/Email/Call)

**OpenAI Process:**
- Contextualizes based on previous interaction
- Adapts tone for channel
- Creates urgency without being pushy

**Output:**
- Personalized follow-up message

---

## Integration Flow

```
Lead Submission (Frontend)
    ↓
n8n Webhook Trigger
    ↓
Python Agents:
    ├─ Lead Enrichment (scrapes website)
    ├─ Design Analysis (identifies pain points)
    └─ Data → PostgreSQL + Airtable
    ↓
OpenAI Orchestration:
    ├─ Reads directives (/directives/*.md)
    ├─ Applies 70/30 rule
    ├─ Generates personalized pitch
    └─ Creates sales script
    ↓
Retell AI Voice Call:
    ├─ Initiates call with script
    ├─ Sub-second response time
    ├─ Handles objections dynamically
    └─ Records transcript
    ↓
Webhook Events:
    ├─ call_started → Update lead status
    ├─ call_ended → Log duration, transcript
    └─ call_analyzed → Extract sentiment, next action
    ↓
Post-Call Actions:
    ├─ Update lead score (PostgreSQL + Airtable)
    ├─ Trigger no-show recovery (if needed)
    └─ Generate follow-up (OpenAI)
```

---

## Testing Your Setup

### 1. Test OpenAI Connection

```bash
curl https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

**Expected:** JSON response with AI completion

### 2. Test Retell AI Connection

```bash
curl -X GET "https://api.retellai.com/list-agents" \
  -H "Authorization: Bearer retell_api_key_c58e9eef342f635414a6a43a7cfb" \
  -H "x-retell-workspace-id: org_I9kjd4HODiRJODlq"
```

**Expected:** JSON list of agents

### 3. Test Full Integration

```bash
# After VPS deployment
curl -X POST http://yourdomain.com/api/leads \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "company_name": "Test Company",
    "website_url": "https://example.com",
    "phone": "+1234567890",
    "intent": "Website redesign"
  }'
```

**Expected Flow:**
1. Lead created in PostgreSQL + Airtable
2. Website enrichment triggered
3. Design analysis completed
4. OpenAI generates pitch
5. (Manual trigger) Retell AI calls prospect
6. Webhook events logged

---

## Cost Estimates

### Per Lead Processing:

| Service | Cost | Details |
|---------|------|---------|
| **OpenAI** | $0.10 - $0.30 | Pitch generation + analysis |
| **Retell AI** | $0.10 - $0.30/min | Voice call (avg 3-5 min) |
| **Total per call** | **$0.50 - $1.80** | End-to-end automation |

**ROI Calculation:**
- If you close 1 in 10 leads
- Average deal value: $15,000
- Cost per deal: $5 - $18
- **ROI: 833x - 3000x**

---

## Key Features Enabled

✅ **Autonomous Sales Calls**
- AI-powered voice conversations
- Sub-second response time
- Natural language understanding

✅ **Intelligent Pitch Generation**
- Personalized to each prospect
- Data-driven insights
- Consultative positioning

✅ **Real-time Analysis**
- Sentiment tracking
- Objection detection
- Next-action recommendations

✅ **Multi-channel Recovery**
- Automated SMS/Email/Call sequences
- Contextual follow-ups
- Engagement tracking

---

## Documentation Reference

- **OpenAI Service:** `execution/openai_service.py`
- **Retell Integration:** `execution/retell_bridge.py`
- **Complete Retell Guide:** `docs/RETELL_AI_SETUP.md`
- **Airtable Setup:** `docs/AIRTABLE_SETUP.md` or `AIRTABLE_SUMMARY.md`
- **Full Deployment:** `DEPLOYMENT.md`
- **Quick Start:** `QUICKSTART.md`

---

## Troubleshooting

### "OpenAI API key invalid"
- Verify key starts with `sk-proj-` or `sk-`
- Check billing is enabled
- Ensure API access is active

### "Retell AI webhook not receiving"
- Check URL is publicly accessible (HTTPS required)
- Verify webhook configuration in dashboard
- Check VPS firewall allows inbound

### "Agent not responding"
- Check agent is active in dashboard
- Verify OpenAI model is set correctly
- Review agent prompt for issues

---

## Next Steps

1. ✅ Get OpenAI API key
2. ✅ Create Retell AI agent
3. ✅ Update `.env` with all credentials
4. ✅ Deploy to Hostinger VPS: `./deploy.sh`
5. ✅ Test integration end-to-end
6. ✅ Monitor first calls and optimize

**You're ready to deploy KnowVA with OpenAI + Retell AI!** 🚀
