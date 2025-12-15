# Airtable Quick Reference for KnowVA

## Getting Your Developer API Key

**Step-by-step:**

1. **Login to Airtable**
   - Go to: https://airtable.com/account
   
2. **Generate API Key**
   - Scroll to the **API** section
   - Click **Generate API key**
   - Copy the key (format: `keyXXXXXXXXXXXXXX`)
   
3. **Add to .env file**
   ```env
   AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX
   ```

**Important:**
- ⚠️ This key gives full access to all your bases
- 🔒 Never commit it to Git
- 🔄 Rotate every 6-12 months

---

## Getting Your Base ID

**Step-by-step:**

1. **Create or Open Base**
   - Go to: https://airtable.com/
   - Create new base: **+ Create → Base → Start from scratch**
   - Name it: `KnowVA CRM`

2. **Copy Base ID from URL**
   - Look at the URL: `https://airtable.com/appXXXXXXXXXXXXXX/...`
   - The `appXXXXXXXXXXXXXX` part is your Base ID
   
3. **Add to .env file**
   ```env
   AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX
   ```

---

## Required Table Schemas

### Table 1: Leads
```
Name: Leads

Fields:
├─ Email              (Single line text) ← PRIMARY FIELD
├─ Company            (Single line text)
├─ Website            (URL)
├─ Phone              (Phone number)
├─ Status             (Single select)
│   └─ Options: New, Contacted, Qualified, Lost, Won
├─ Lead Score         (Number) Integer, 0-100
├─ Intent             (Long text)
├─ Created At         (Created time)
└─ Last Updated       (Last modified time)
```

### Table 2: Calls
```
Name: Calls

Fields:
├─ Call ID            (Single line text) ← PRIMARY FIELD
├─ Lead               (Link to record → Leads)
├─ Transcript         (Long text)
├─ Sentiment          (Single select)
│   └─ Options: Very Positive, Positive, Neutral, Negative, Very Negative
├─ Objection Level    (Number) Integer, 0-3
├─ Duration (seconds) (Number) Integer
├─ Call Status        (Single select)
│   └─ Options: Initiated, In Progress, Completed, Failed, Analyzed
├─ Started At         (Date) Include time
├─ Ended At           (Date) Include time
├─ Next Action        (Single select)
│   └─ Options: Send Proposal, Follow Up Email, Nurture Sequence, Disqualify
└─ Recording URL      (URL)
```

### Table 3: Recovery Attempts
```
Name: Recovery Attempts

Fields:
├─ Attempt ID         (Autonumber) ← PRIMARY FIELD
├─ Lead               (Link to record → Leads)
├─ Attempt Number     (Number) Integer, 1-3
├─ Channel            (Single select)
│   └─ Options: SMS, Email, Call
├─ Message Content    (Long text)
├─ Response Received  (Checkbox)
├─ Sent At            (Created time)
└─ Responded At       (Date) Include time
```

### Table 4: Design Analysis
```
Name: Design Analysis

Fields:
├─ Analysis ID        (Autonumber) ← PRIMARY FIELD
├─ Lead               (Link to record → Leads)
├─ Website URL        (URL)
├─ Color Palette      (Long text) For JSON data
├─ Pain Points        (Long text)
├─ Performance Score  (Number) Integer, 0-100
├─ Accessibility Score (Number) Integer, 0-100
├─ Mobile Responsive  (Checkbox)
├─ Recommendations    (Long text)
└─ Analyzed At        (Created time)
```

---

## Setup Verification

### Test API Connection
```bash
curl -X GET "https://api.airtable.com/v0/YOUR_BASE_ID/Leads" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

**Expected Response:** JSON with empty records array (if no data yet)

### Create Test Record
```bash
curl -X POST "https://api.airtable.com/v0/YOUR_BASE_ID/Leads" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "records": [{
      "fields": {
        "Email": "test@example.com",
        "Company": "Test Co",
        "Status": "New",
        "Lead Score": 50
      }
    }]
  }'
```

**Expected Response:** JSON with created record ID

---

## Common Issues & Solutions

### "Invalid authentication token"
**Cause:** Wrong API key or format
**Solution:** 
- Verify key starts with `key`
- Copy directly from Airtable account page
- No extra spaces or characters

### "Table not found"
**Cause:** Table name mismatch or doesn't exist
**Solution:**
- Check table names are exact (case-sensitive)
- "Leads" not "leads"
- Create missing tables manually

### "Field not found"
**Cause:** Field name mismatch
**Solution:**
- Check field names match exactly
- "Lead Score" not "LeadScore"
- Review table schemas above

### "Invalid request - Bad Request"
**Cause:** Wrong data type for field
**Solution:**
- Lead Score must be a number, not string
- Status must be one of the defined options
- Check field types in schema

---

## Rate Limits

| Plan | Rate Limit |
|------|------------|
| Free | 5 requests/second/base |
| Plus | 10 requests/second/base |
| Pro  | 50 requests/second/base |

**KnowVA stays well within these limits**

---

## Security Checklist

- [ ] API key stored in `.env` file
- [ ] `.env` file in `.gitignore`
- [ ] API key never hardcoded in source
- [ ] VPS access restricted
- [ ] Regular key rotation scheduled
- [ ] Activity monitoring enabled

---

## Quick Commands

### Run Airtable Setup Verification
```bash
cd /opt/knowva/execution
python setup_airtable.py
```

### View Airtable Integration in KnowVA
```bash
# Test lead creation
curl -X POST http://localhost:8000/api/leads \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","company_name":"Test"}'

# Check if data appears in Airtable base
```

---

## Resources

- **Account Settings:** https://airtable.com/account
- **API Documentation:** https://airtable.com/developers/web/api/introduction
- **Your Bases:** https://airtable.com/
- **Community Forum:** https://community.airtable.com/

---

## Complete .env Configuration

```env
# Airtable Settings
AIRTABLE_API_KEY=keyXXXXXXXXXXXXXX         # From account settings
AIRTABLE_BASE_ID=appXXXXXXXXXXXXXX         # From base URL

# Table Names (optional - defaults shown)
AIRTABLE_LEADS_TABLE=Leads
AIRTABLE_CALLS_TABLE=Calls
AIRTABLE_RECOVERY_TABLE=Recovery Attempts
AIRTABLE_ANALYSIS_TABLE=Design Analysis
```

---

**Your Airtable is now ready for KnowVA!** ✓
