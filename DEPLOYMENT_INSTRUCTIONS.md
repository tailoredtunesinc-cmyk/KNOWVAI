# 🚀 KnowVA Complete Deployment Instructions

## ✅ Step 1: Environment Files Updated
**Files created with all credentials:**
- `.env.production.ready` - VPS environment
- `frontend-env-ready.txt` - Frontend environment

**Copy these contents to your actual `.env` files**

---

## 📦 Step 2: Frontend Build (Manual - Run on your Windows machine)

**Open PowerShell/Command Prompt and run:**

```powershell
cd C:\Users\Arto\Desktop\KNOWVAI\knowva---voice-ai-intelligence

# Install dependencies (may take 2-3 minutes)
npm install

# Build for production
npm run build

# This creates the 'dist' folder ready for deployment
```

**If npm install fails:**
```powershell
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
Remove-Item -Recurse -Force node_modules
npm install
```

---

## 🖥️ Step 3: VPS Deployment

**Upload files to VPS:**

```powershell
# From your Windows machine
scp -r C:\Users\Arto\Desktop\KNOWVAI root@72.61.79.237:/opt/knowva
```

**SSH into VPS and deploy:**

```bash
ssh root@72.61.79.237
cd /opt/knowva

# Copy environment file
cp .env.production.ready .env

# Make executable and deploy
chmod +x deploy.sh
./deploy.sh

# Check services
docker-compose ps
```

**Expected output:**
```
     Name                   Command               State                    Ports
-----------------------------------------------------------------------------------
knowva-agents     uvicorn main:app --host 0. ...   Up      0.0.0.0:8000->8000/tcp
knowva-nginx      /docker-entrypoint.sh ngin ...   Up      0.0.0.0:443->443/tcp, 0.0.0.0:80->80/tcp
knowva-n8n        docker-entrypoint.sh n8n        Up      0.0.0.0:5678->5678/tcp
knowva-postgres   docker-entrypoint.sh postgres   Up      5432/tcp
```

---

## 🌐 Step 4: DNS Configuration

**Since your domain uses external nameservers, you'll need to configure DNS manually:**

1. **Go to your domain registrar's DNS management**
2. **Add these A records:**
   ```
   Type: A
   Name: @
   Value: 72.61.79.237
   TTL: 14400

   Type: A  
   Name: www
   Value: 72.61.79.237
   TTL: 14400

   Type: A
   Name: api
   Value: 72.61.79.237
   TTL: 14400
   ```

3. **Wait 2-4 hours for DNS propagation**

---

## 🔒 Step 5: SSL Certificate

**After DNS propagates, install SSL:**

```bash
# On VPS
certbot --nginx -d theknownetworkcorp.com -d www.theknownetworkcorp.com

# Test renewal
certbot renew --dry-run
```

---

## ☁️ Step 6: Vercel Deployment

**Deploy frontend to Vercel:**

1. **Go to [vercel.com](https://vercel.com) and sign up/login**
2. **Click "New Project"**
3. **Connect your GitHub repository** (or upload manually)
4. **Configure build settings:**
   - **Framework Preset:** Vite
   - **Root Directory:** `knowva---voice-ai-intelligence`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`

5. **Add Environment Variables:**
   ```
   VITE_GEMINI_API_KEY=AIzaSyC1NhJKaNP_8fDRCsNMQNIAhV1iXU1g2tA
   VITE_API_URL=https://api.theknownetworkcorp.com
   VITE_RETELL_DEMO_AGENT_ID=agent_a4c11f5a0cbedd9dfac1358e01
   ```

6. **Deploy**

---

## ✅ Step 7: Testing Checklist

**Test each component:**

1. **Frontend:**
   - Visit `https://your-vercel-domain.vercel.app`
   - Gemini console should work
   - Lead form should submit

2. **Backend API:**
   - `https://api.theknownetworkcorp.com/health` → Should return JSON
   - `https://api.theknownetworkcorp.com/api/health` → Should return healthy

3. **n8n:**
   - `https://theknownetworkcorp.com/n8n/` → Login screen

4. **Voice Demo:**
   - Click "Try Voice AI" button → Retell widget should open

5. **Lead Submission:**
   - Submit lead form → Check Airtable for new record

---

## 🆘 Troubleshooting

**If frontend build fails:**
```bash
# Clear cache and reinstall
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**If VPS deployment fails:**
```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Rebuild if needed
docker-compose up -d --build
```

**If SSL fails:**
```bash
# Check DNS first
nslookup theknownetworkcorp.com

# Then retry certbot
certbot --nginx -d theknownetworkcorp.com
```

---

## 📊 Success Metrics

**✅ MVP Complete When:**
- [ ] Frontend loads at production URL
- [ ] Gemini demo console analyzes input
- [ ] Lead form submits successfully
- [ ] Data appears in Airtable
- [ ] SSL certificate is valid
- [ ] No console errors

**🎯 Full Functionality When:**
- [ ] Voice demo works with Retell agent
- [ ] Automated sales calls trigger
- [ ] No-show recovery SMS/Email works
- [ ] All services integrated

---

## 🎉 You're Almost There!

**Timeline to completion:** 2-3 hours

**Current Status:**
✅ All credentials configured
✅ Retell agent created
✅ Environment files ready
⏳ Frontend build (in progress)
⏳ VPS deployment (next)
⏳ DNS/SSL configuration (next)
⏳ Vercel deployment (next)
⏳ Testing (final)

**Need help with any step?** Let me know! 🚀