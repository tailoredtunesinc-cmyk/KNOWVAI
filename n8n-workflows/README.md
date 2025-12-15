# n8n Workflows for KnowVA

This directory contains n8n workflow templates for the KnowVA Voice AI platform.

## Available Workflows

### 1. Lead Processing Workflow
- **File**: `lead-processing.json`
- **Trigger**: Webhook from Vercel frontend
- **Actions**:
  - Create lead in PostgreSQL
  - Trigger Python enrichment agent
  - Trigger design analyzer
  - Update Airtable CRM

### 2. No-Show Recovery Workflow
- **File**: `no-show-recovery.json`
- **Trigger**: Failed call event
- **Actions**:
  - Wait 2 hours
  - Send SMS (Attempt 1)
  - Wait 24 hours
  - Send Email (Attempt 2)
  - Wait 48 hours
  - Schedule follow-up call (Attempt 3)

### 3. Voice Call Orchestration
- **File**: `voice-call-orchestration.json`
- **Trigger**: Enrichment complete
- **Actions**:
  - Fetch Gemini-generated script
  - Initiate Retell AI call
  - Log call status
  - Handle post-call actions

## How to Import

1. Access n8n at `http://your-lightsail-ip/n8n/`
2. Go to **Workflows** > **Import from File**
3. Select the JSON file
4. Configure environment variables
5. Activate the workflow

## Required Environment Variables

Set these in n8n settings:
- `POSTGRES_CONNECTION_STRING`
- `AIRTABLE_API_KEY`
- `AIRTABLE_BASE_ID`
- `GEMINI_API_KEY`
- `RETELL_API_KEY`
- `TWILIO_ACCOUNT_SID` (for SMS)
- `TWILIO_AUTH_TOKEN`
- `SENDGRID_API_KEY` (for Email)
