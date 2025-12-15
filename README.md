# KnowVA - Voice AI Intelligence Platform

> Production-grade Voice AI Agency Platform for high-ticket B2B sales, featuring autonomous sales logic and multi-channel no-show recovery protocol.

## What is KnowVA?

KnowVA is a layered AI organization where the **Orchestrator** (Gemini) interprets the **Directives** (IP) to trigger the **Execution Layer** (VPS/n8n/Python). The platform autonomously qualifies leads, conducts sales calls, and executes recovery sequences.

## Core Features

- **Autonomous Lead Enrichment**: Scrapes and analyzes prospect websites for pain points
- **Design Analysis**: Identifies website design issues and generates personalized pitches
- **Voice AI Calls**: Sub-second response time via Retell AI WebRTC engine
- **No-Show Recovery**: Automated 3-stage SMS/Email/Call sequence
- **Context Memory**: PostgreSQL-backed agent memory for personalized interactions
- **Workflow Automation**: n8n orchestration for complex business logic

## Architecture

### 3-Layer Design

```
┌─────────────────────────────────────────────────────────────┐
│ Layer 1: Directives (The Constitution)                     │
│ /directives - Governance, Sales Playbook, Orchestration SOP │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Layer 2: Orchestration (Gemini Pro 2.5)                    │
│ Observe → Plan → Execute → Reflect                          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Layer 3: Execution (VPS Agents)                            │
│ n8n Workflows + Python Agents + PostgreSQL                  │
└─────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Component | Provider | Role |
|-----------|----------|------|
| **Domain/DNS** | Hostinger | Primary digital identity |
| **Automation Core** | Hostinger VPS (Docker) | Dedicated compute for n8n & Python |
| **Voice Engine** | Retell AI | Low-latency WebRTC speech-to-speech |
| **Orchestration** | Google Gemini 2.5 Pro | Centralized decision-maker |
| **Data Layer** | Airtable / PostgreSQL | CRM + Context Memory |
| **Frontend** | Vercel | Global edge delivery |

## Quick Start

**Get running in 15 minutes:**

1. Clone the repository
2. Configure `.env` file (see `.env.example`)
3. Run `./deploy.sh` on your Hostinger VPS
4. Import n8n workflows
5. Deploy frontend to Vercel

See [QUICKSTART.md](QUICKSTART.md) for detailed instructions.

## Project Structure

```
KNOWVAI/
├── directives/              # Layer 1: The Constitution
│   ├── 01_governance.md     # Authority & Scarcity Rules
│   ├── 02_sales_playbook.md # Objection Handling & Recovery
│   └── 03_orchestration_sop.md # Data Blending Rules
│
├── execution/               # Layer 3: Python Agents
│   ├── main.py             # FastAPI application
│   ├── database.py         # PostgreSQL manager
│   ├── lead_enrichment.py  # Data scraper agent
│   ├── design_analyzer.py  # Website analysis agent
│   └── retell_bridge.py    # Voice AI integration
│
├── n8n-workflows/          # n8n automation templates
│   ├── lead-processing.json
│   ├── no-show-recovery.json
│   └── voice-call-orchestration.json
│
├── knowva---voice-ai-intelligence/ # Frontend (React/Vite)
│   ├── components/
│   ├── services/
│   └── directives/
│
├── nginx/                  # Reverse proxy config
│   └── nginx.conf
│
├── docker-compose.yml      # Full stack deployment
├── init-db.sql            # Database schema
├── deploy.sh              # Automated deployment script
├── .env.example           # Environment template
├── DEPLOYMENT.md          # Detailed deployment guide
├── QUICKSTART.md          # 15-minute setup guide
└── README.md              # This file
```

## Essential Workflow: The Autonomous Pitch

1. **Lead Input**: User provides URL + contact info on frontend
2. **VPS Trigger**: Vercel webhook hits Hostinger VPS (n8n)
3. **Enrichment**: n8n triggers Python Data Scraper Agent
4. **Strategy**: Gemini receives consolidated data (pain points, colors, tech stack)
5. **Pitch Generation**: Gemini follows 70/30 Rule (70% pain, 30% design)
6. **Voice Execution**: Retell AI initiates ultra-low latency demo call
7. **Post-Call**: Transcript & Lead Score written to Airtable + PostgreSQL
8. **Recovery**: If no-show, automated 3-stage sequence begins

## API Endpoints

### Lead Management
- `POST /api/leads` - Create new lead
- `GET /api/leads/{id}` - Retrieve lead info

### Data Analysis
- `POST /api/enrich/lead` - Trigger lead enrichment
- `POST /api/analyze/design` - Trigger design analysis
- `GET /api/analysis/{lead_id}` - Get analysis results

### Voice Calls
- `POST /api/call/initiate` - Initiate Retell AI call
- `POST /api/webhook/retell` - Retell webhook handler
- `GET /api/transcript/{call_id}` - Get call transcript

### Automation
- `POST /api/webhook/n8n` - n8n webhook handler

## Environment Variables

Required configuration (see `.env.example`):

```env
# Database
POSTGRES_PASSWORD=

# n8n
N8N_USER=
N8N_PASSWORD=

# AI Services
GEMINI_API_KEY=
RETELL_API_KEY=
RETELL_AGENT_ID=

# CRM
AIRTABLE_API_KEY=
AIRTABLE_BASE_ID=

# Communication
TWILIO_ACCOUNT_SID=
SENDGRID_API_KEY=

# Deployment
DOMAIN_NAME=
VPS_IP=
```

## Deployment

### Hostinger VPS Deployment

```bash
# SSH into VPS
ssh root@your-vps-ip

# Upload files
scp -r KNOWVAI root@your-vps-ip:/opt/knowva

# Deploy
cd /opt/knowva
cp .env.example .env
nano .env  # Configure your environment
chmod +x deploy.sh
sudo ./deploy.sh
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete instructions.

### Frontend Deployment (Vercel)

```bash
cd knowva---voice-ai-intelligence
npm install
vercel deploy --prod
```

Configure environment variables in Vercel dashboard:
- `GEMINI_API_KEY`
- `VITE_API_URL` (your VPS API endpoint)

## Development

### Local Frontend Development

```bash
cd knowva---voice-ai-intelligence
npm install
npm run dev
```

### Local Backend Development

```bash
# Start Docker services
docker-compose up -d postgres

# Run Python agents locally
cd execution
pip install -r requirements.txt
uvicorn main:app --reload
```

## Monitoring & Maintenance

### View Logs
```bash
docker-compose logs -f [service-name]
```

### Restart Services
```bash
docker-compose restart
```

### Backup Database
```bash
docker exec knowva-postgres pg_dump -U knowva_user knowva > backup.sql
```

### Update Application
```bash
git pull
docker-compose down
docker-compose up -d --build
```

## Security

- All services run in isolated Docker containers
- UFW firewall configured by deployment script
- SSL/TLS encryption via Certbot
- Environment variables for sensitive data
- Rate limiting on API endpoints via Nginx

## Performance

- **Voice Response Time**: < 1 second (Retell AI WebRTC)
- **API Response Time**: < 200ms average
- **Database Queries**: Optimized with indexes
- **Frontend Delivery**: Edge network via Vercel
- **Concurrent Calls**: Scales with VPS resources

## Troubleshooting

**Services won't start?**
```bash
docker-compose logs [service-name]
```

**Can't access n8n?**
```bash
docker-compose restart nginx
```

**Database connection failed?**
```bash
docker-compose restart postgres
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed troubleshooting.

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

Proprietary - All Rights Reserved

## Support

For issues or questions:
- Review documentation in `/docs`
- Check service logs
- Verify environment configuration

---

**Built with:** Docker, Python, FastAPI, n8n, PostgreSQL, React, Vite, Google Gemini, Retell AI

**Deployed on:** Hostinger VPS + Vercel Edge Network
