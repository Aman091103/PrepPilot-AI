# 🚀 Deployment Guide

## Pre-Deployment Checklist

Before deploying to production, ensure you've completed these steps:

### ✅ Security

- [ ] Change all default passwords in `docker-compose.yml`
- [ ] Use strong passwords (min 16 characters, mixed case, numbers, symbols)
- [ ] Store secrets in environment variables, never in code
- [ ] Enable HTTPS with SSL certificates (Let's Encrypt recommended)
- [ ] Configure CORS to allow only your domain (remove `*` wildcard)
- [ ] Enable rate limiting on API endpoints
- [ ] Set up firewall rules (allow only ports 80, 443, 22)
- [ ] Review Firebase security rules
- [ ] Enable database encryption at rest
- [ ] Set up regular database backups

### ✅ Environment Configuration

- [ ] Create production `.env` file from `.env.production.example`
- [ ] Verify all API keys are production-ready
- [ ] Update `CORS_ORIGINS` with production domains
- [ ] Set `DEBUG=false` in production
- [ ] Configure proper logging levels
- [ ] Set up monitoring and alerting (Sentry, DataDog, etc.)

### ✅ Database

- [ ] Run database migrations
- [ ] Seed initial data if needed
- [ ] Configure automated backups
- [ ] Set up replication if needed
- [ ] Monitor database performance

### ✅ Performance

- [ ] Enable CDN for static assets
- [ ] Configure caching headers
- [ ] Optimize images and assets
- [ ] Enable gzip/brotli compression
- [ ] Set up Redis for caching
- [ ] Configure load balancing if needed

---

## Deployment Options

### Option 1: Docker Compose (Recommended for Small-Medium Scale)

**Best for:** Single server deployments, development staging

#### Steps:

1. **Clone repository on your server:**
```bash
ssh user@your-server-ip
git clone https://github.com/yourusername/ai-interviewer.git
cd ai-interviewer
```

2. **Create production environment file:**
```bash
cp .env.production.example .env
nano .env  # Edit with your production values
```

3. **Update sensitive values:**
```env
POSTGRES_PASSWORD=YOUR_STRONG_PASSWORD_HERE
AZURE_OPENAI_API_KEY=your_actual_key
OPENAI_API_KEY=your_actual_key
CORS_ORIGINS=https://yourdomain.com
VITE_API_BASE_URL=https://api.yourdomain.com
```

4. **Build and start services:**
```bash
docker-compose -f docker-compose.prod.yml up -d --build
```

5. **Initialize database:**
```bash
docker-compose exec backend python scripts/init_db.py
docker-compose exec backend python scripts/load_qdrant_data.py
```

6. **Verify deployment:**
```bash
docker-compose ps  # All services should be "Up"
curl http://localhost:8000/health  # Should return {"status": "healthy"}
```

7. **Set up Nginx reverse proxy (optional but recommended):**
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/api/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

### Option 2: Railway (Fastest & Easiest)

**Best for:** Quick deployments, prototypes, startups

#### Backend Deployment:

1. **Install Railway CLI:**
```bash
npm i -g @railway/cli
```

2. **Login and initialize:**
```bash
cd backend
railway login
railway init
```

3. **Add PostgreSQL and Redis:**
```bash
railway add postgresql
railway add redis
railway add qdrant  # May need manual setup
```

4. **Set environment variables in Railway dashboard:**
- Go to your project → Variables
- Add all variables from `.env.example`
- Railway will auto-populate `DATABASE_URL` and `REDIS_URL`

5. **Deploy:**
```bash
railway up
```

6. **Get your backend URL:**
```bash
railway domain  # e.g., your-app.railway.app
```

#### Frontend Deployment:

1. **Update frontend `.env`:**
```env
VITE_API_BASE_URL=https://your-backend.railway.app
```

2. **Deploy to Vercel/Netlify:**

**Vercel:**
```bash
cd frontend
npm i -g vercel
vercel --prod
```

**Netlify:**
```bash
cd frontend
npm run build
npx netlify-cli deploy --prod --dir=dist
```

---

### Option 3: AWS (Enterprise Grade)

**Best for:** Large scale production, enterprise applications

#### Architecture:
- **Frontend**: S3 + CloudFront
- **Backend**: ECS/Fargate or EC2 with Auto Scaling
- **Database**: RDS PostgreSQL
- **Cache**: ElastiCache Redis
- **Vector DB**: EC2 instance with Qdrant

#### Steps:

**1. Set up RDS PostgreSQL:**
```bash
aws rds create-db-instance \
    --db-instance-identifier ai-interview-db \
    --db-instance-class db.t3.medium \
    --engine postgres \
    --master-username postgres \
    --master-user-password YOUR_PASSWORD \
    --allocated-storage 20
```

**2. Deploy Backend to ECS:**
```bash
# Build and push Docker image
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com

docker build -t ai-interview-backend backend/
docker tag ai-interview-backend:latest YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/ai-interview-backend:latest
docker push YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/ai-interview-backend:latest

# Create ECS task definition and service (use AWS Console or CLI)
```

**3. Deploy Frontend to S3 + CloudFront:**
```bash
cd frontend
npm run build

# Upload to S3
aws s3 sync dist/ s3://ai-interview-frontend/

# Create CloudFront distribution
aws cloudfront create-distribution \
    --origin-domain-name ai-interview-frontend.s3.amazonaws.com \
    --default-root-object index.html
```

**4. Configure Route 53 for DNS**

---

### Option 4: Google Cloud Platform

**Best for:** Google Cloud users, need for GKE

#### Steps:

**1. Deploy Backend to Cloud Run:**
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-interview-backend backend/
gcloud run deploy ai-interview-backend \
    --image gcr.io/PROJECT_ID/ai-interview-backend \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars "DATABASE_URL=postgresql://..." \
    --set-env-vars "AZURE_OPENAI_API_KEY=..."
```

**2. Deploy Frontend to Firebase Hosting:**
```bash
cd frontend
npm run build
firebase init hosting
firebase deploy --only hosting
```

---

### Option 5: Heroku

**Best for:** Simple deployments, MVPs

#### Backend:
```bash
cd backend
heroku create ai-interview-api

# Add addons
heroku addons:create heroku-postgresql:hobby-dev
heroku addons:create heroku-redis:hobby-dev

# Set environment variables
heroku config:set LLM_PROVIDER=azure
heroku config:set AZURE_OPENAI_API_KEY=your_key

# Deploy
git push heroku main
```

#### Frontend:
```bash
cd frontend
heroku create ai-interview-web
heroku buildpacks:set heroku/nodejs
git push heroku main
```

---

## Post-Deployment

### 1. Verify Health Checks

```bash
# Backend
curl https://api.yourdomain.com/health

# Frontend
curl https://yourdomain.com/health
```

### 2. Test Core Functionality

- [ ] User can sign up and log in
- [ ] User can create interview session
- [ ] Chat interface works
- [ ] Code editor functions
- [ ] Timer displays correctly
- [ ] AI responses are received
- [ ] Interview can be completed

### 3. Set Up Monitoring

**Sentry (Error Tracking):**
```bash
pip install sentry-sdk
npm install @sentry/react
```

**Uptime Monitoring:**
- UptimeRobot: https://uptimerobot.com
- Pingdom: https://www.pingdom.com

**Application Monitoring:**
- New Relic
- DataDog
- AWS CloudWatch

### 4. Configure Backups

**Database Backup Script:**
```bash
#!/bin/bash
# backup-db.sh
DATE=$(date +%Y%m%d_%H%M%S)
docker exec ai-interview-postgres pg_dump -U postgres ai_interviewer > backup_$DATE.sql
aws s3 cp backup_$DATE.sql s3://your-backup-bucket/
```

**Cron job (daily at 2 AM):**
```bash
0 2 * * * /path/to/backup-db.sh
```

### 5. Set Up CI/CD

**GitHub Actions Example:**
```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy Backend
        run: |
          docker build -t backend backend/
          docker push your-registry/backend
          
      - name: Deploy Frontend
        run: |
          cd frontend
          npm ci
          npm run build
          aws s3 sync dist/ s3://your-bucket/
```

---

## Troubleshooting

### Container won't start
```bash
docker-compose logs backend  # Check logs
docker-compose restart backend  # Restart service
```

### Database connection issues
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Connect to database
docker-compose exec postgres psql -U postgres -d ai_interviewer
```

### Out of memory
```bash
# Increase Docker memory limits in docker-compose.yml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 2G
```

---

## Scaling Considerations

### Horizontal Scaling
- Use load balancer (Nginx, HAProxy, AWS ELB)
- Deploy multiple backend instances
- Use shared Redis for session management
- Centralized PostgreSQL with read replicas

### Vertical Scaling
- Increase container resources
- Upgrade database instance
- Add more RAM/CPU to server

### Cost Optimization
- Use spot instances (AWS, GCP)
- Enable auto-scaling based on traffic
- Set up CloudFront/CDN for static assets
- Optimize Docker images (multi-stage builds)

---

## Support

For deployment issues:
- Check logs: `docker-compose logs -f`
- GitHub Issues: https://github.com/yourusername/ai-interviewer/issues
- Email: support@yourdomain.com
