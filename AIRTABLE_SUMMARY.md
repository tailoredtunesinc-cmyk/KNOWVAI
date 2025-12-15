# Airtable Setup Summary for KnowVA

## What You Need to Do

### Step 1: Get Developer API Key (2 minutes)

1. Go to: **https://airtable.com/account**
2. Scroll to **API** section
3. Click **Generate API key**
4. Copy the key (format: `keyXXXXXXXXXXXXXX`)

**Add to .env file:**
```env
AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX
```

---

### Step 2: Create Base & Get Base ID (3 minutes)

1. Go to: **https://airtable.com/**
2. Click **+ Create → Base → Start from scratch**
3. Name it: **KnowVA CRM**
4. Look at URL: `https://airtable.com/appXXXXXXXXXXXXXX/...`
5. Copy the `appXXXXXXXXXXXXXX` part

**Add to .env file:**
```env
AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX
```

---

### Step 3: Create Tables (10 minutes)

Use the automated setup script OR create manually:

**Option A - Automated (Recommended):**
```bash
cd /opt/knowva/execution
python setup_airtable.py
```

**Option B - Manual:**
Create 4 tables with exact names and fields:

#### Table 1: Leads
- Email (Single line text) - Primary
- Company (Single line text)
- Website (URL)
- Phone (Phone number)
- Status (Single select: New, Contacted, Qualified, Lost, Won)
- Lead Score (Number, 0-100)
- Intent (Long text)
- Created At (Created time)
- Last Updated (Last modified time)

#### Table 2: Calls
- Call ID (Single line text) - Primary
- Lead (Link to Leads)
- Transcript (Long text)
- Sentiment (Single select: Very Positive, Positive, Neutral, Negative, Very Negative)
- Objection Level (Number, 0-3)
- Duration (seconds) (Number)
- Call Status (Single select: Initiated, In Progress, Completed, Failed, Analyzed)
- Started At (Date with time)
- Ended At (Date with time)
- Next Action (Single select: Send Proposal, Follow Up Email, Nurture Sequence, Disqualify)
- Recording URL (URL)

#### Table 3: Recovery Attempts
- Attempt ID (Autonumber) - Primary
- Lead (Link to Leads)
- Attempt Number (Number, 1-3)
- Channel (Single select: SMS, Email, Call)
- Message Content (Long text)
- Response Received (Checkbox)
- Sent At (Created time)
- Responded At (Date with time)

#### Table 4: Design Analysis
- Analysis ID (Autonumber) - Primary
- Lead (Link to Leads)
- Website URL (URL)
- Color Palette (Long text)
- Pain Points (Long text)
- Performance Score (Number, 0-100)
- Accessibility Score (Number, 0-100)
- Mobile Responsive (Checkbox)
- Recommendations (Long text)
- Analyzed At (Created time)

---

### Step 4: Test Connection (1 minute)

```bash
# Test API connection
curl -X GET "https://api.airtable.com/v0/YOUR_BASE_ID/Leads" \
  -H "Authorization: Bearer YOUR_API_KEY"

# Should return: {"records":[]}
```

---

## Documentation Files Created

1. **docs/AIRTABLE_SETUP.md** - Complete detailed guide
2. **docs/AIRTABLE_QUICK_REFERENCE.md** - Quick reference card with all schemas
3. **execution/setup_airtable.py** - Automated setup verification script

---

## Required Scopes

Developer API keys have **full access** to all your bases by default. This includes:

✅ Read records (`data.records:read`)
✅ Write records (`data.records:write`)
✅ Read schema (`schema.bases:read`)
✅ Write schema (`schema.bases:write`)

**No additional configuration needed!**

---

## Complete .env Configuration

```env
# Airtable - Developer API Key Method
AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX         # From https://airtable.com/account
AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX         # From base URL

# Table Names (optional - defaults)
AIRTABLE_LEADS_TABLE=Leads
AIRTABLE_CALLS_TABLE=Calls
AIRTABLE_RECOVERY_TABLE=Recovery Attempts
AIRTABLE_ANALYSIS_TABLE=Design Analysis
```

---

## How KnowVA Uses Airtable

### Data Flow:
```
Frontend Lead Submission
    ↓
n8n Webhook Trigger
    ↓
Python Agent: Lead Enrichment
    ↓
PostgreSQL (Primary Storage) + Airtable (CRM View)
    ↓
Gemini Orchestration
    ↓
Retell AI Voice Call
    ↓
Call Transcript → PostgreSQL + Airtable
    ↓
No-Show Recovery (if needed) → Airtable tracking
```

### What Gets Stored in Airtable:

**Leads Table:**
- All lead information
- Lead score (0-100)
- Current status
- Enrichment data

**Calls Table:**
- Call transcripts
- Sentiment analysis
- Objection levels
- Next actions

**Recovery Attempts Table:**
- SMS/Email/Call attempts
- Response tracking
- Multi-channel sequence progress

**Design Analysis Table:**
- Website analysis results
- Pain points identified
- Recommendations generated

---

## Security Best Practices

🔒 **NEVER commit API keys to Git**
- Already configured in `.gitignore`

🔑 **Rotate keys regularly**
- Every 6-12 months
- After team member changes

👥 **Limit VPS access**
- Only authorized personnel
- API key has full base access

📊 **Monitor usage**
- Check Airtable activity logs
- Watch for unusual patterns

---

## Troubleshooting

### "Invalid authentication token"
✅ Verify key starts with `key`
✅ Copy directly from account page
✅ No extra spaces

### "Table not found"
✅ Check exact table names (case-sensitive)
✅ "Leads" not "leads"

### "Field not found"  
✅ Match field names exactly
✅ "Lead Score" not "LeadScore"

### Rate limit errors
✅ Free: 5 req/sec
✅ Plus: 10 req/sec
✅ Pro: 50 req/sec
(KnowVA stays within limits)

---

## Quick Test Commands

### Verify Setup
```bash
python execution/setup_airtable.py
```

### Create Test Lead
```bash
curl -X POST http://localhost:8000/api/leads \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "company_name": "Test Company",
    "website_url": "https://example.com",
    "phone": "+1234567890",
    "intent": "Website redesign"
  }'
```

### Check Airtable
- Go to your base
- Refresh the Leads table
- You should see the test record

---

## Resources

- **Account Settings:** https://airtable.com/account
- **Your Bases:** https://airtable.com/
- **API Docs:** https://airtable.com/developers/web/api/introduction
- **Community:** https://community.airtable.com/

---

## Next Steps After Airtable Setup

1. ✅ API key obtained and added to `.env`
2. ✅ Base ID obtained and added to `.env`
3. ✅ All 4 tables created with correct schemas
4. ✅ Connection tested successfully

**Now you can:**
- Continue with VPS deployment (`./deploy.sh`)
- Configure other API keys (Gemini, Retell, etc.)
- Import n8n workflows
- Deploy frontend to Vercel

---

**Your Airtable integration is ready for KnowVA!** 🚀
