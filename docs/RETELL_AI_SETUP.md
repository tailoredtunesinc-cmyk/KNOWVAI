## Retell AI Setup Guide for KnowVA

Complete guide for configuring Retell AI voice engine with your KnowVA deployment.

### Your Retell AI Credentials

```env
RETELL_API_KEY=retell_api_key_c58e9eef342f635414a6a43a7cfb
RETELL_WORKSPACE_ID=org_I9kjd4HODiRJODlq
RETELL_WORKSPACE_NAME=manager@theknownetworkcorp.com's
```

---

## Step 1: Access Retell AI Dashboard

1. Go to: **https://dashboard.retellai.com/**
2. Login with your account: `manager@theknownetworkcorp.com`
3. You should see workspace: **manager@theknownetworkcorp.com's**

---

## Step 2: Create Your Voice Agent

### A. Navigate to Agents

1. Click **Agents** in the left sidebar
2. Click **Create Agent** button

### B. Configure Agent Settings

**Basic Settings:**
```
Agent Name: KnowVA Sales Agent
Agent Type: Prompt-based Agent (recommended for dynamic conversations)
```

**Voice Settings:**
```
Voice Provider: ElevenLabs (recommended) or Deepgram
Voice: Choose a professional, confident voice
  - Male: "Adam" or "Antoni" (authoritative, consultative)
  - Female: "Rachel" or "Bella" (professional, warm)
Speed: 1.0x (natural pace)
Stability: 0.75 (clear and consistent)
```

**LLM Configuration:**
```
LLM Provider: OpenAI (you're using OpenAI)
Model: gpt-4 or gpt-4-turbo
Temperature: 0.7 (balanced creativity and consistency)
```

**Agent Prompt:**
```
You are a high-ticket B2B sales consultant for KnowVA, a premium Voice AI agency.

Your Role:
- Conduct professional sales discovery calls
- Identify business pain points and opportunities
- Position KnowVA as a strategic partner for Voice AI solutions
- Qualify leads for our consulting services

Your Approach:
- Be consultative, not pushy
- Ask insightful questions about their current challenges
- Listen actively and reference specific points from their website analysis
- Focus on business outcomes and ROI
- Maintain authority and scarcity (limited availability, high-value positioning)

Guidelines:
- Never quote prices below $10,000
- Position services as strategic investments, not costs
- Use the insights from our pre-call website analysis
- If they show interest, book a follow-up strategy call
- If they object, understand the root cause before responding

Tone: Professional, confident, consultative, data-driven

Call Structure:
1. Introduction (10 sec) - Who you are and why you're calling
2. Hook (20 sec) - Share a specific insight from their website
3. Discovery (60 sec) - Ask about their goals and challenges  
4. Value Proposition (40 sec) - Explain how KnowVA can help
5. Close (30 sec) - Clear call-to-action
```

**Advanced Settings:**
```
Response Latency: Low (< 1 second)
Interruption Sensitivity: Medium
Ambient Sound: Office (professional environment)
End Call After Silence: 10 seconds
Max Call Duration: 10 minutes
```

### C. Enable Features

**Check these boxes:**
- [x] Enable call recording
- [x] Enable transcript
- [x] Enable sentiment analysis
- [x] Enable interruption handling
- [x] Enable background noise suppression

### D. Save Agent

1. Click **Create Agent**
2. **Copy the Agent ID** - You'll need this!
   - Format: `agent_XXXXXXXXXXXXXXXX`
3. Add to your `.env` file:
   ```env
   RETELL_AGENT_ID=agent_XXXXXXXXXXXXXXXX
   ```

---

## Step 3: Configure Webhook for Call Events

### A. Navigate to Webhooks

1. Go to **Settings** → **Webhooks**
2. Click **Add Webhook**

### B. Configure Webhook

**Webhook URL:**
```
https://yourdomain.com/api/webhook/retell
```
(Replace `yourdomain.com` with your actual domain)

**Events to Subscribe:**
- [x] `call_started` - When call begins
- [x] `call_ended` - When call completes
- [x] `call_analyzed` - When analysis is ready

**Webhook Secret:**
- Copy the secret key generated
- Add to `.env`:
  ```env
  RETELL_WEBHOOK_SECRET=whsec_XXXXXXXXXXXXXXXX
  ```

**Retry Policy:**
- Max Retries: 3
- Timeout: 10 seconds

### C. Test Webhook

1. Click **Send Test Event**
2. Check your VPS logs:
   ```bash
   docker-compose logs -f python-agents
   ```
3. You should see: "Retell webhook received: test_event"

---

## Step 4: Purchase Phone Number (Optional)

If you want to use Retell's telephony:

### A. Navigate to Phone Numbers

1. Go to **Phone Numbers** in sidebar
2. Click **Buy Number**

### B. Select Number

**Configuration:**
```
Country: United States (+1)
Type: Local or Toll-Free
Area Code: Your preferred area code (e.g., 212 for NY, 415 for SF)
```

### C. Assign to Agent

1. After purchase, click on the number
2. Set **Inbound Agent**: KnowVA Sales Agent
3. Enable **Call Recording**: Yes
4. Save changes

### D. Add to Environment

```env
RETELL_PHONE_NUMBER=+1XXXXXXXXXX
```

---

## Step 5: Test Your Setup

### A. Test API Connection

```bash
curl -X GET "https://api.retellai.com/list-agents" \
  -H "Authorization: Bearer retell_api_key_c58e9eef342f635414a6a43a7cfb" \
  -H "x-retell-workspace-id: org_I9kjd4HODiRJODlq"
```

**Expected Response:** JSON list of your agents

### B. Test Call Creation

```bash
curl -X POST "https://api.retellai.com/create-phone-call" \
  -H "Authorization: Bearer retell_api_key_c58e9eef342f635414a6a43a7cfb" \
  -H "x-retell-workspace-id: org_I9kjd4HODiRJODlq" \
  -H "Content-Type: application/json" \
  -d '{
    "from_number": "+1YOUR_RETELL_NUMBER",
    "to_number": "+1YOUR_TEST_NUMBER",
    "agent_id": "agent_XXXXXXXXXXXXXXXX",
    "metadata": {
      "lead_id": "test_lead_123",
      "source": "manual_test"
    }
  }'
```

**Expected Response:** Call created with `call_id`

### C. Test Through KnowVA API

```bash
curl -X POST http://yourdomain.com/api/call/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "lead_id": "test_lead_123",
    "phone": "+1YOUR_TEST_NUMBER",
    "script": "Hi, this is a test call from KnowVA..."
  }'
```

---

## Step 6: Configure Advanced Features

### A. Custom LLM Integration (Optional)

If you want to use your own LLM endpoint:

1. Go to **Settings** → **Custom LLM**
2. Enter your endpoint: `https://yourdomain.com/api/llm`
3. Configure headers and authentication

### B. Call Analysis Settings

1. Go to **Agent Settings** → **Analysis**
2. Configure what to extract:
   - [x] Sentiment
   - [x] Keywords
   - [x] Action items
   - [x] Objections
   - [x] Intent classification

### C. Transfer Numbers (Optional)

Set up call transfers for complex scenarios:

1. Go to **Agent Settings** → **Transfer**
2. Add transfer numbers:
   - Sales Team: +1XXXXXXXXXX
   - Technical Support: +1XXXXXXXXXX
3. Configure transfer conditions in agent prompt

---

## Complete .env Configuration

```env
# ============================================
# Voice Engine - Retell AI
# ============================================
# Your API Key
RETELL_API_KEY=retell_api_key_c58e9eef342f635414a6a43a7cfb

# Your Workspace
RETELL_WORKSPACE_ID=org_I9kjd4HODiRJODlq

# Agent ID (from Step 2)
RETELL_AGENT_ID=agent_XXXXXXXXXXXXXXXX

# Phone Number (from Step 4, optional)
RETELL_PHONE_NUMBER=+1XXXXXXXXXX

# Webhook URL (auto-configured)
RETELL_WEBHOOK_URL=https://yourdomain.com/api/webhook/retell

# Webhook Secret (from Step 3)
RETELL_WEBHOOK_SECRET=whsec_XXXXXXXXXXXXXXXX
```

---

## Webhook Event Flow

### Event 1: `call_started`

Triggered when call begins. Use this to:
- Update lead status to "In Call"
- Log call start time
- Send real-time notifications

**Payload Example:**
```json
{
  "event": "call_started",
  "call": {
    "call_id": "Jabr9TXYYJHfvl6Syypi88rdAHYHmcq6",
    "agent_id": "agent_XXXXXXXXXXXXXXXX",
    "from_number": "+12137771234",
    "to_number": "+12137771235",
    "direction": "outbound",
    "start_timestamp": 1714608475945,
    "metadata": {
      "lead_id": "lead_12345"
    }
  }
}
```

### Event 2: `call_ended`

Triggered when call completes. Use this to:
- Update call status
- Log call duration
- Trigger immediate follow-up actions

**Payload Example:**
```json
{
  "event": "call_ended",
  "call": {
    "call_id": "Jabr9TXYYJHfvl6Syypi88rdAHYHmcq6",
    "call_status": "ended",
    "disconnection_reason": "user_hangup",
    "duration": 157,
    "end_timestamp": 1714608632945,
    "transcript": "Full transcript here...",
    "metadata": {
      "lead_id": "lead_12345"
    }
  }
}
```

### Event 3: `call_analyzed`

Triggered after AI analysis completes. Use this to:
- Extract sentiment and objections
- Update lead score
- Determine next actions (follow-up, proposal, disqualify)

**Payload Example:**
```json
{
  "event": "call_analyzed",
  "call": {
    "call_id": "Jabr9TXYYJHfvl6Syypi88rdAHYHmcq6",
    "call_analysis": {
      "sentiment": "positive",
      "intent": "interested",
      "keywords": ["website redesign", "conversion", "ROI"],
      "objections": ["pricing", "timeline"],
      "action_items": ["send proposal", "schedule demo"],
      "summary": "Prospect interested in website redesign..."
    }
  }
}
```

---

## Best Practices

### 1. Call Quality

- **Test with real numbers** before going live
- **Monitor latency** - keep under 1 second
- **Review recordings** to improve agent prompts
- **A/B test different voices** to find what converts best

### 2. Webhook Reliability

- **Implement idempotency** - same webhook may be sent multiple times
- **Validate webhook signatures** - use RETELL_WEBHOOK_SECRET
- **Return 2xx status quickly** - process async if needed
- **Log all webhook payloads** for debugging

### 3. Agent Optimization

- **Iterate on prompts** based on call outcomes
- **Use dynamic variables** to personalize each call
- **Set realistic expectations** in agent prompt
- **Monitor agent behavior** in dashboard analytics

### 4. Cost Management

- **Average call cost**: $0.10 - $0.30 per minute
- **Monitor concurrent calls** to stay within limits
- **Use batch calling** for cost-effective outreach
- **Set max call duration** to prevent runaway costs

---

## Troubleshooting

### "Invalid API key"
**Solution:**
- Verify key: `retell_api_key_c58e9eef342f635414a6a43a7cfb`
- Check workspace ID: `org_I9kjd4HODiRJODlq`
- Ensure both are in headers

### "Agent not found"
**Solution:**
- Verify agent was created successfully
- Check agent ID in dashboard
- Ensure agent is active (not archived)

### "Webhook not receiving events"
**Solution:**
- Check webhook URL is publicly accessible
- Verify HTTPS is enabled (required)
- Check firewall allows Retell IPs
- Review webhook logs in dashboard

### "Call quality issues"
**Solution:**
- Check internet connection stability
- Reduce background noise
- Try different voice providers
- Adjust response latency settings

---

## Resources

- **Dashboard:** https://dashboard.retellai.com/
- **API Docs:** https://docs.retellai.com/
- **Webhook Docs:** https://docs.retellai.com/features/webhook-overview
- **Support:** https://docs.retellai.com/general/support
- **Status Page:** https://status.retellai.com/

---

## Next Steps

After completing this setup:

1. ✅ Agent created and configured
2. ✅ Webhook endpoint set up
3. ✅ Phone number purchased (optional)
4. ✅ Test calls completed successfully

**You can now:**
- Integrate with KnowVA lead processing workflow
- Start making automated sales calls
- Monitor call analytics in dashboard
- Optimize agent performance based on data

---

**Your Retell AI integration is ready!** 🎤
