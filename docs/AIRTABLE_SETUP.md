# Airtable Setup Guide for KnowVA

Complete guide to setting up Airtable CRM and obtaining API credentials.

## Step 1: Create Airtable Account

1. Go to https://airtable.com/
2. Click **Sign up for free**
3. Complete registration (email verification required)

## Step 2: Get Your Developer API Key

### Method: Developer API Key (Recommended for KnowVA)

1. **Navigate to Account Settings:**
   - Go to https://airtable.com/account
   - Or: Click your profile icon (top right) → **Account**

2. **Generate API Key:**
   - Scroll down to the **API** section
   - Click **Generate API key**
   - Your API key will appear (format: `keyXXXXXXXXXXXXXX`)
   - **IMPORTANT:** Copy the key immediately and store it securely!

3. **Save Your API Key:**
   ```
   AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX
   ```

**Note:** The developer API key has full access to all your bases. Keep it secure and never commit it to Git.

## Step 3: Create KnowVA CRM Base

1. **Create New Base:**
   - Go to https://airtable.com/
   - Click **+ Create** → **Base**
   - Choose **Start from scratch**
   - Name it: `KnowVA CRM`

2. **Get Your Base ID:**
   - Open your base
   - Look at the URL: `https://airtable.com/appXXXXXXXXXXXXXX/...`
   - The `appXXXXXXXXXXXXXX` part is your Base ID
   - Copy it: 
     ```
     AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX
     ```

## Step 4: Automated Table Setup

We've created an automated Python script to set up all your tables with the correct schema. You can run this after deployment or create tables manually.

### Option A: Automated Setup (Recommended)

Run the setup script from your VPS:

```bash
cd /opt/knowva/execution
python setup_airtable.py
```

This will automatically create all tables with proper fields, types, and configurations.

### Option B: Manual Table Creation

If you prefer to create tables manually, follow the schemas below:

### Table 1: Leads

1. Create a new table named **Leads**
2. Add the following fields:

| Field Name | Field Type | Configuration |
|------------|-----------|---------------|
| Email | Single line text | Primary field |
| Company | Single line text | |
| Website | URL | |
| Phone | Phone number | |
| Status | Single select | Options: New, Contacted, Qualified, Lost, Won |
| Lead Score | Number | Integer, 0-100 |
| Intent | Long text | |
| Created At | Created time | |
| Last Updated | Last modified time | |

### Table 2: Calls

1. Create a new table named **Calls**
2. Add the following fields:

| Field Name | Field Type | Configuration |
|------------|-----------|---------------|
| Call ID | Single line text | Primary field |
| Lead | Link to record | Link to Leads table |
| Transcript | Long text | |
| Sentiment | Single select | Options: Very Positive, Positive, Neutral, Negative, Very Negative |
| Objection Level | Number | Integer, 0-3 |
| Duration (seconds) | Number | Integer |
| Call Status | Single select | Options: Initiated, In Progress, Completed, Failed, Analyzed |
| Started At | Date | Include time |
| Ended At | Date | Include time |
| Next Action | Single select | Options: Send Proposal, Follow Up Email, Nurture Sequence, Disqualify |
| Recording URL | URL | |

### Table 3: Recovery Attempts

1. Create a new table named **Recovery Attempts**
2. Add the following fields:

| Field Name | Field Type | Configuration |
|------------|-----------|---------------|
| Attempt ID | Autonumber | Primary field |
| Lead | Link to record | Link to Leads table |
| Attempt Number | Number | Integer, 1-3 |
| Channel | Single select | Options: SMS, Email, Call |
| Message Content | Long text | |
| Response Received | Checkbox | |
| Sent At | Created time | |
| Responded At | Date | Include time |

### Table 4: Design Analysis (Optional)

1. Create a new table named **Design Analysis**
2. Add the following fields:

| Field Name | Field Type | Configuration |
|------------|-----------|---------------|
| Analysis ID | Autonumber | Primary field |
| Lead | Link to record | Link to Leads table |
| Website URL | URL | |
| Color Palette | Long text | JSON format |
| Pain Points | Multiple select | Create options as you discover them |
| Performance Score | Number | Integer, 0-100 |
| Accessibility Score | Number | Integer, 0-100 |
| Mobile Responsive | Checkbox | |
| Recommendations | Long text | |
| Analyzed At | Created time | |

## Step 5: Configure Views (Optional but Recommended)

### Leads Table Views:

1. **All Leads** (Grid view) - Default view
2. **Hot Leads** (Filter: Lead Score > 70)
3. **Need Follow-up** (Filter: Status = "Contacted")
4. **By Status** (Kanban view, grouped by Status)

### Calls Table Views:

1. **Recent Calls** (Sort by Started At, descending)
2. **High Objections** (Filter: Objection Level >= 2)
3. **Positive Sentiment** (Filter: Sentiment = "Positive" OR "Very Positive")

## Step 6: Set Up Automations (Optional)

You can create Airtable automations to complement your n8n workflows:

1. **New Lead Alert:**
   - Trigger: When record enters view "New Leads"
   - Action: Send email notification

2. **High-Value Lead Alert:**
   - Trigger: When Lead Score > 80
   - Action: Send Slack/Email notification

3. **Stale Lead Reminder:**
   - Trigger: When "Last Updated" is more than 7 days ago
   - Action: Send reminder

## Step 7: Configure API Integration

### Test Your API Key

You can test your Developer API Key using curl:

```bash
# List records from Leads table
curl -X GET "https://api.airtable.com/v0/YOUR_BASE_ID/Leads" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

### Test Creating a Record

```bash
curl -X POST "https://api.airtable.com/v0/YOUR_BASE_ID/Leads" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "records": [
      {
        "fields": {
          "Email": "test@example.com",
          "Company": "Test Company",
          "Website": "https://example.com",
          "Status": "New",
          "Lead Score": 50
        }
      }
    ]
  }'
```

## Step 8: Add to KnowVA Environment

Add your credentials to `.env` file:

```env
# Airtable Configuration
AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX
AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX

# Table Names (optional - using defaults)
AIRTABLE_LEADS_TABLE=Leads
AIRTABLE_CALLS_TABLE=Calls
AIRTABLE_RECOVERY_TABLE=Recovery Attempts
AIRTABLE_ANALYSIS_TABLE=Design Analysis
```

## Rate Limits

Airtable API has the following rate limits:

- **Free Plan:** 5 requests per second per base
- **Plus Plan:** 10 requests per second per base
- **Pro/Enterprise:** 50 requests per second per base

KnowVA is designed to stay well within these limits.

## Troubleshooting

### "Invalid authentication token" Error

**Solution:**
- Verify API key is correctly copied (starts with `key`)
- Check that you're using the Authorization header: `Bearer YOUR_API_KEY`
- Ensure the API key is from your Airtable account settings

### "Table not found" Error

**Solution:**
- Check Base ID is correct
- Verify table names match exactly (case-sensitive)
- Ensure token has access to the base

### "Permission denied" Error

**Solution:**
- Verify the API key has access to the base
- Developer API keys have full access by default
- Check that the Base ID is correct

## Security Best Practices

1. **Never commit API keys to Git**
   - Use `.env` file (already in `.gitignore`)
   - Never hardcode API keys in source code
   
2. **Use separate API keys for different environments**
   - Create different Airtable accounts for dev/prod
   - Or use separate workspaces

3. **Regularly rotate API keys**
   - Regenerate API key every 6-12 months
   - Delete old keys after rotation

4. **Restrict VPS access**
   - Only authorized personnel should access the VPS
   - The API key gives full access to all your bases

5. **Monitor API usage**
   - Check Airtable activity logs regularly
   - Watch for unexpected API calls
   - Set up alerts for unusual patterns

## Support Resources

- **Airtable API Docs:** https://airtable.com/developers/web/api/introduction
- **Personal Access Tokens:** https://airtable.com/developers/web/guides/personal-access-tokens
- **Community Forum:** https://community.airtable.com/
- **API Status:** https://status.airtable.com/

---

**Your Airtable integration is now ready for KnowVA!**
