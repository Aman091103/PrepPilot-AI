# 🤖 AI Interview Platform

<div align="center">

![AI Interview Platform](https://img.shields.io/badge/AI-Interview%20Platform-00F6FF?style=for-the-badge)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://reactjs.org)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

**An intelligent, AI-powered technical interview platform with real-time evaluation, code execution, and adaptive questioning.**

[Features](#-features) • [Demo](#-demo) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [API Docs](#-api-documentation) • [Contributing](#-contributing)

</div>

---

## 🌟 Features

### 🎯 Core Features
- **🗣️ Dual Interview Modes**
  - **Chat Interface**: Text-based interviews with rich markdown support
  - **Voice Interface**: Real-time voice conversation with AI avatar and visual feedback
  
- **💻 Integrated Code Editor**
  - Monaco Editor with syntax highlighting
  - Multi-language support
  - Real-time code submission and evaluation
  - Resizable split-screen layout

- **🧠 AI-Powered Intelligence**
  - **RAG (Retrieval Augmented Generation)**: Context-aware questions from Qdrant vector database
  - **Multi-Agent System**: Specialized agents for questioning, evaluation, SWOT analysis, and cheating detection
  - **Adaptive Difficulty**: Questions adjust based on candidate performance
  - **Multi-LLM Support**: Azure OpenAI, Groq, and OpenAI

- **⏱️ Advanced Time Management**
  - Dynamic time allocation based on question difficulty
  - Real-time timer with visual feedback
  - Time tracking per question for performance analysis
  - Timeout handling with retry mechanisms

- **🔍 Cheating Detection**
  - Typing speed analysis
  - Copy-paste detection
  - Answer pattern recognition
  - Automated rejection of suspicious responses

- **📊 Comprehensive Evaluation**
  - Real-time scoring and feedback
  - SWOT analysis generation
  - Skill-based assessment
  - Performance metrics and insights

- **🔐 Secure Authentication**
  - Firebase authentication integration
  - Protected routes and session management
  - Role-based access control

### 🎨 User Experience
- Modern, glass-morphism UI design
- Responsive layout for all devices
- Real-time typing indicators
- Voice recognition and text-to-speech
- Session history and resume capability
- Export interview results


---

## 📸 Demo

### Chat Interview Interface
![Chat Interview](docs/images/chat-interview.png)
> Real-time chat-based interview with integrated code editor and timer

### Voice Meet Interface
![Voice Meet](docs/images/voice-meet.png)
> Interactive voice interview with AI avatar and real-time transcript

### Dashboard
![Dashboard](docs/images/dashboard.png)
> Comprehensive dashboard with session management and analytics

---


---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                          FRONTEND (React)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Chat         │  │ Voice Meet   │  │  Dashboard   │          │
│  │ Interview    │  │ Interface    │  │  & Auth      │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         │                  │                  │                  │
│         └──────────────────┴──────────────────┘                 │
│                            │                                     │
│                    REST API (Axios)                             │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────┴────────────────────────────────────┐
│                       BACKEND (FastAPI)                          │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    API Layer (v1)                          │  │
│  │  - Session Management  - Message Handling  - Employees    │  │
│  └─────────────────────────┬─────────────────────────────────┘  │
│                            │                                     │
│  ┌─────────────────────────┴─────────────────────────────────┐  │
│  │              Core Orchestrator & State Machine            │  │
│  │  States: greeting → questioning → awaiting_code →         │  │
│  │          evaluation → swot_analysis → completed           │  │
│  └─────────────────────────┬─────────────────────────────────┘  │
│                            │                                     │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                    AI Agents Layer                         │ │
│  │  ┌──────────┐  ┌───────────┐  ┌──────┐  ┌─────────────┐ │ │
│  │  │Question  │  │Evaluation │  │ SWOT │  │  Cheating   │ │ │
│  │  │ Agent    │  │  Agent    │  │Agent │  │   Agent     │ │ │
│  │  └──────────┘  └───────────┘  └──────┘  └─────────────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
│                            │                                     │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                    Services Layer                          │ │
│  │  ┌──────────┐  ┌───────────┐  ┌────────────────────────┐ │ │
│  │  │   LLM    │  │ Embedding │  │  Vector (RAG)          │ │ │
│  │  │ Service  │  │  Service  │  │  Service               │ │ │
│  │  └──────────┘  └───────────┘  └────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────┴────────────────────────────────────┐
│                    Infrastructure Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  PostgreSQL  │  │   Qdrant     │  │    Redis     │          │
│  │  (Sessions,  │  │   (Vector    │  │   (Cache)    │          │
│  │  Employees)  │  │    Store)    │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

### Project Structure

```bash
```bash
ai-interviewer/
├── 📁 backend/                 # FastAPI Python Backend
│   ├── app/
│   │   ├── agents/            # AI Agent System
│   │   │   ├── base.py       # Base agent class
│   │   │   ├── question_agent.py    # Question generation
│   │   │   ├── evaluation_agent.py  # Answer evaluation
│   │   │   ├── swot_agent.py       # SWOT analysis
│   │   │   ├── cheating_agent.py   # Cheating detection
│   │   │   └── coding_agent.py     # Code evaluation
│   │   │
│   │   ├── api/v1/           # REST API Endpoints
│   │   │   ├── endpoints/    # Route handlers
│   │   │   └── router.py     # Main router
│   │   │
│   │   ├── core/             # Business Logic
│   │   │   ├── orchestrator.py     # State machine
│   │   │   └── session_manager.py  # Session handling
│   │   │
│   │   ├── models/           # Data Models
│   │   │   ├── database.py   # SQLAlchemy models
│   │   │   ├── schemas.py    # Pydantic schemas
│   │   │   └── enums.py      # Enumerations
│   │   │
│   │   ├── services/         # External Services
│   │   │   ├── llm_service.py       # LLM integration
│   │   │   ├── embedding_service.py # Embeddings
│   │   │   ├── vector_service.py    # Qdrant RAG
│   │   │   ├── employee_service.py  # Employee data
│   │   │   └── question_service.py  # Question mgmt
│   │   │
│   │   ├── config/           # Configuration
│   │   │   ├── settings.py   # App settings
│   │   │   └── database.py   # DB configuration
│   │   │
│   │   ├── utils/            # Utilities
│   │   │   ├── prompts.py    # LLM prompts
│   │   │   ├── formatters.py # Data formatting
│   │   │   └── validators.py # Input validation
│   │   │
│   │   └── main.py           # FastAPI app
│   │
│   ├── scripts/              # Setup & Utility Scripts
│   │   ├── init_db.py       # Initialize database
│   │   ├── reset_and_seed_db.py  # Seed test data
│   │   ├── load_qdrant_data.py   # Load vector data
│   │   └── list_employees.py     # List employees
│   │
│   ├── requirements.txt      # Python dependencies
│   ├── docker-compose.yml    # Infrastructure services
│   └── .env.example          # Environment template
│
└── 📁 frontend/               # React + Vite Frontend
    ├── src/
    │   ├── components/       # Reusable Components
    │   │   ├── chat/        # Chat components
    │   │   │   ├── MessageList/
    │   │   │   ├── ChatInput/
    │   │   │   ├── VoiceRecorder/
    │   │   │   └── TypingIndicator/
    │   │   │
    │   │   ├── meet/        # Voice meet components
    │   │   │   ├── AIAvatar/
    │   │   │   ├── VideoPreview/
    │   │   │   ├── CodeEditor/
    │   │   │   ├── TranscriptPreview/
    │   │   │   └── VoiceVisualizer/
    │   │   │
    │   │   ├── layout/      # Layout components
    │   │   │   ├── Header/
    │   │   │   ├── Container/
    │   │   │   └── PageBackground/
    │   │   │
    │   │   └── ui/          # UI primitives
    │   │       ├── Button/
    │   │       ├── Card/
    │   │       ├── CodeEditor/
    │   │       ├── Timer/
    │   │       └── Avatar/
    │   │
    │   ├── pages/           # Page Components
    │   │   ├── ChatInterview/   # Chat interview page
    │   │   ├── VoiceMeet/       # Voice interview page
    │   │   ├── Dashboard/       # Dashboard page
    │   │   └── Login/           # Login page
    │   │
    │   ├── services/        # API Services
    │   │   └── api.js       # API client (Axios)
    │   │
    │   ├── context/         # React Context
    │   │   └── AuthContext.jsx  # Authentication
    │   │
    │   ├── hooks/           # Custom Hooks
    │   │   ├── useVoiceRecognition.js
    │   │   └── useTextToSpeech.js
    │   │
    │   ├── config/          # Configuration
    │   │   └── firebase.js  # Firebase config
    │   │
    │   ├── styles/          # Global Styles
    │   │   ├── global.css
    │   │   └── tokens.css   # Design tokens
    │   │
    │   ├── App.jsx          # Root component
    │   └── main.jsx         # Entry point
    │
    ├── package.json         # Node dependencies
    ├── vite.config.js       # Vite configuration
    └── .env.example         # Environment template
```

---

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have the following installed:


---

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have the following installed:

| Tool | Version | Purpose |
|------|---------|---------|
| 🐍 **Python** | 3.10+ | Backend runtime |
| 📦 **Node.js** | 18+ | Frontend runtime |
| 🐳 **Docker** | 20+ | Container runtime |
| 🐋 **Docker Compose** | 2.0+ | Multi-container orchestration |

### One-Command Setup (Coming Soon)

```bash
curl -fsSL https://raw.githubusercontent.com/yourusername/ai-interviewer/main/install.sh | bash
```

### Manual Setup

#### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/ai-interviewer.git
cd ai-interviewer
```

#### 2️⃣ Start Infrastructure Services

Start PostgreSQL, Qdrant, and Redis using Docker Compose:


#### 2️⃣ Start Infrastructure Services

Start PostgreSQL, Qdrant, and Redis using Docker Compose:

```bash
cd backend
docker-compose up -d

# Verify all services are running
docker-compose ps
```

**Services Started:**
- 🐘 **PostgreSQL** → `localhost:5432` (Database)
- 🔍 **Qdrant** → `localhost:6333` (Vector Database)
- 🔴 **Redis** → `localhost:6379` (Cache)

#### 3️⃣ Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Configure Environment Variables:**

Create `.env` file in the backend directory:

```bash
cp .env.example .env
```


Edit `backend/.env` with your credentials:

```env
# ============= LLM CONFIGURATION =============
# Choose your LLM provider: azure, groq, or openai
LLM_PROVIDER=azure

# Azure OpenAI (Recommended for enterprise)
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-01
AZURE_OPENAI_MODEL=gpt-4o-mini-2024-07-18

# OR Groq (Fast inference)
GROQ_API_KEY=your-groq-key-here
GROQ_MODEL=llama-3.1-8b-instant

# OR OpenAI
OPENAI_API_KEY=your-openai-key-here
OPENAI_MODEL=gpt-4o-mini

# ============= EMBEDDINGS =============
OPENAI_API_KEY=your-openai-key-here
EMBEDDING_MODEL=text-embedding-ada-002

# ============= DATABASE =============
DATABASE_URL=postgresql://postgres:postgres123@localhost:5432/ai_interviewer

# ============= VECTOR DATABASE =============
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=interview_questions

# ============= CACHE =============
REDIS_URL=redis://localhost:6379

# ============= APPLICATION =============
APP_ENV=development
DEBUG=true
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

**Initialize Database:**

```bash
# Initialize database tables
python scripts/init_db.py

# Seed with test data (optional but recommended)
python scripts/reset_and_seed_db.py

# Load interview questions into Qdrant vector store
python scripts/load_qdrant_data.py
```

**Start Backend Server:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

✅ Backend running at: **http://localhost:8000**  
📚 API Documentation: **http://localhost:8000/docs**  
📖 ReDoc: **http://localhost:8000/redoc**

#### 4️⃣ Frontend Setup

Open a new terminal:


#### 4️⃣ Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env
```

Edit `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
```

**Start Development Server:**

```bash
npm run dev
```

✅ Frontend running at: **http://localhost:5173**

#### 5️⃣ Firebase Authentication Setup

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Create a new project or select existing
3. Enable **Email/Password** authentication
4. Create a web app and copy the configuration
5. Update `frontend/src/config/firebase.js`:

```javascript
const firebaseConfig = {
  apiKey: "AIza...",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abcdef"
};
```

#### 6️⃣ Create Your First User

1. Navigate to **http://localhost:5173**
2. Click "Sign Up"
3. Create an account with email and password
4. Log in and start interviewing!

---

## 📚 Usage Guide

### Starting an Interview

1. **Log In** with your credentials
2. Navigate to the **Dashboard**
3. Select an **employee profile** (or create one)
4. Choose a **project** to interview for
5. Select **interview mode**:
   - 💬 **Chat Mode**: Text-based interview with code editor
   - 🎤 **Voice Mode**: Voice interview with AI avatar
6. Start the session!

### During the Interview

#### Chat Mode Features
- ⏱️ **Timer**: Each question has a time limit based on difficulty
- 💻 **Code Editor**: Click "Code" button to open Monaco editor
  - Write your solution
  - Resize panels by dragging the separator
  - Submit code with or without explanation
- 📝 **Markdown Support**: Rich text formatting in questions and feedback
- 🔄 **Real-time Evaluation**: Instant scoring and feedback

#### Voice Mode Features
- 🎙️ **Voice Recognition**: Speak your answers naturally
- 🤖 **AI Avatar**: Visual feedback and engagement
- 📜 **Live Transcript**: Real-time transcription
- 💻 **Code Editor**: Same coding capabilities as chat mode
- 🎨 **Voice Visualizer**: Visual feedback while speaking

### Cheating Detection
The system automatically monitors:
- ⚡ **Typing Speed**: Detects unrealistic typing patterns
- 📋 **Copy-Paste Behavior**: Identifies pasted content
- ⏰ **Time Anomalies**: Flags suspicious completion times

### Interview Completion
At the end of the interview, you'll receive:
- 📊 **Performance Score**: Overall rating
- 💪 **Strengths**: What you did well
- 🎯 **Weaknesses**: Areas for improvement
- 🚀 **Opportunities**: Growth suggestions
- ⚠️ **Threats**: Potential risks or gaps

---

## 🔧 Development

### Backend Development

```bash
cd backend

# Run with auto-reload
uvicorn app.main:app --reload --port 8000

# Run tests (coming soon)
pytest

# Database migrations
alembic upgrade head

# Check code quality
black app/
flake8 app/
mypy app/
```

### Frontend Development

```bash
cd frontend

# Development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

### Environment Variables

#### Backend `.env` Variables


### Environment Variables

#### Backend `.env`

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `LLM_PROVIDER` | LLM provider (azure/groq/openai) | Yes | - |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key | If using Azure | - |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | If using Azure | - |
| `GROQ_API_KEY` | Groq API key | If using Groq | - |
| `OPENAI_API_KEY` | OpenAI API key | Yes (for embeddings) | - |
| `DATABASE_URL` | PostgreSQL connection string | Yes | - |
| `QDRANT_HOST` | Qdrant host | Yes | localhost |
| `QDRANT_PORT` | Qdrant port | Yes | 6333 |
| `REDIS_URL` | Redis connection string | Yes | - |
| `CORS_ORIGINS` | Allowed CORS origins | Yes | * |

#### Frontend `.env`

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `VITE_API_BASE_URL` | Backend API URL | Yes | http://localhost:8000 |
| `VITE_API_TIMEOUT` | API request timeout (ms) | No | 30000 |

---

## 📡 API Documentation

### Core Endpoints

#### Session Management

```http
POST /api/v1/chat/session/create
Content-Type: application/json

{
  "employee_id": "uuid",
  "project_id": "uuid",
  "session_type": "chat",
  "client_name": "Company Name",
  "role": "Backend Developer",
  "skills": ["Python", "FastAPI", "PostgreSQL"],
  "experience_level": "mid"
}
```

#### Send Message

```http
POST /api/v1/chat/session/{session_id}/message
Content-Type: application/json

{
  "content": "Answer to the question...",
  "time_spent": 45.5
}
```

#### Get Session History

```http
GET /api/v1/chat/session/{session_id}
```

#### End Session

```http
POST /api/v1/chat/session/{session_id}/end
```

### Employee Management

```http
GET /api/v1/employees/              # List all employees
GET /api/v1/employees/{id}          # Get employee details
GET /api/v1/employees/{id}/projects # Get employee projects
POST /api/v1/employees/             # Create employee
PUT /api/v1/employees/{id}          # Update employee
DELETE /api/v1/employees/{id}       # Delete employee
```

### Response Schemas

<details>
<summary>Click to expand schemas</summary>

**Session Response:**
```json
{
  "session_id": "uuid",
  "employee_id": "uuid",
  "project_id": "uuid",
  "state": "questioning",
  "welcome_message": "Hello! Let's begin...",
  "estimated_time": 60,
  "created_at": "2026-04-11T10:00:00Z"
}
```

**Message Response:**
```json
{
  "message": "AI response to your answer",
  "state": "questioning",
  "estimated_time": 90,
  "written_context": "Question context for code editor",
  "is_rejected": false,
  "is_complete": false,
  "evaluation": {
    "score": 8.5,
    "feedback": "Great answer! However..."
  }
}
```

</details>

For complete API documentation, visit: **http://localhost:8000/docs**

---

## 🗃️ Database Schema

### Core Tables

#### `employees`
- Stores employee profiles
- Fields: id, name, email, phone, skills, experience_level

#### `projects`
- Project/client information
- Fields: id, name, description, required_skills, difficulty

#### `interview_sessions`
- Active and completed sessions
- Fields: id, employee_id, project_id, state, start_time, end_time, final_score

#### `interview_messages`
- Chat history and evaluations
- Fields: id, session_id, role, content, timestamp, evaluation_data

#### `session_context`
- Session state and metadata
- Fields: session_id, context_data, last_updated

---

## 🧪 Testing

```bash
# Backend tests (coming soon)
cd backend
pytest tests/ -v

# Frontend tests (coming soon)
cd frontend
npm run test

# E2E tests (coming soon)
npm run test:e2e
```

---

## 🐳 Docker Deployment

### Build Docker Images

```bash
# Backend
cd backend
docker build -t ai-interviewer-backend:latest .

# Frontend
cd frontend
docker build -t ai-interviewer-frontend:latest .
```

### Docker Compose (Full Stack)

```bash
docker-compose -f docker-compose.prod.yml up -d
```

---

## ☁️ Hosting Options

### Option 1: Railway (Recommended for Quick Deploy)

**Backend:**
1. Install Railway CLI: `npm i -g @railway/cli`
2. Login: `railway login`
3. Initialize: `railway init`
4. Deploy: `railway up`
5. Add environment variables in Railway dashboard

**Frontend:**
1. Build: `npm run build`
2. Deploy to Railway/Vercel/Netlify

### Option 2: AWS EC2

**Backend:**
```bash
# SSH into EC2
ssh -i key.pem ubuntu@your-ec2-ip

# Install dependencies
sudo apt update
sudo apt install python3.10 python3-pip docker.io docker-compose

# Clone and setup
git clone <repo> && cd ai-interviewer/backend
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with production values

# Run with systemd or PM2
```

**Frontend:**
```bash
# Build locally
npm run build

# Upload to S3 + CloudFront
aws s3 sync dist/ s3://your-bucket/
aws cloudfront create-invalidation --distribution-id ID --paths "/*"
```

### Option 3: Heroku

```bash
# Backend
heroku create ai-interviewer-api
heroku addons:create heroku-postgresql:hobby-dev
heroku addons:create heroku-redis:hobby-dev
git push heroku main

# Frontend
heroku create ai-interviewer-web
heroku buildpacks:set heroku/nodejs
git push heroku main
```

### Option 4: Google Cloud Platform

```bash
# Deploy to Cloud Run
gcloud run deploy ai-interviewer-api \
  --source . \
  --platform managed \
  --region us-central1
```

---

## 🔒 Security Considerations

### Before Production Deployment

- [ ] Change all default passwords in `docker-compose.yml`
- [ ] Use environment variables for all secrets
- [ ] Enable HTTPS with SSL certificates (Let's Encrypt)
- [ ] Configure CORS properly (remove `*` wildcard)
- [ ] Enable rate limiting
- [ ] Add API authentication/authorization
- [ ] Set up monitoring and logging (Sentry, LogRocket)
- [ ] Configure database backups
- [ ] Enable firewall rules
- [ ] Review Firebase security rules
- [ ] Add CSRF protection
- [ ] Implement request validation
- [ ] Set up CI/CD pipeline

---

## 🛠️ Troubleshooting


---

## 🛠️ Troubleshooting

### Common Issues

<details>
<summary><b>🔴 Database Connection Error</b></summary>

**Problem:** `sqlalchemy.exc.OperationalError: could not connect to server`

**Solutions:**
```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart services
docker-compose restart postgres

# Check DATABASE_URL in .env matches docker-compose.yml
# Default: postgresql://postgres:postgres123@localhost:5432/ai_interviewer
```
</details>

<details>
<summary><b>🔴 Qdrant Connection Error</b></summary>

**Problem:** `Could not connect to Qdrant at localhost:6333`

**Solutions:**
```bash
# Check if Qdrant is running
docker-compose ps

# Restart Qdrant
docker-compose restart qdrant

# Reload vector data
python scripts/load_qdrant_data.py
```
</details>

<details>
<summary><b>🔴 LLM API Errors</b></summary>

**Problem:** `401 Unauthorized` or `API key invalid`

**Solutions:**
- Verify API keys in `.env` file
- Check `LLM_PROVIDER` matches your configuration
- Ensure API has sufficient credits/quota
- Test with curl/Postman first
</details>

<details>
<summary><b>🔴 Frontend Not Loading</b></summary>

**Problem:** Blank page or connection refused

**Solutions:**
```bash
# Check backend is running
curl http://localhost:8000/health

# Check CORS settings in backend/.env
CORS_ORIGINS=http://localhost:5173

# Clear browser cache and retry
# Check console for errors (F12)
```
</details>

<details>
<summary><b>🔴 Firebase Authentication Error</b></summary>

**Problem:** `Firebase: Error (auth/configuration-not-found)`

**Solutions:**
- Verify Firebase config in `frontend/src/config/firebase.js`
- Enable Email/Password auth in Firebase Console
- Check Firebase project is active
</details>

<details>
<summary><b>🔴 Port Already in Use</b></summary>

**Problem:** `Address already in use: 0.0.0.0:8000`

**Solutions:**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <pid> /F

# Linux/Mac
lsof -i :8000
kill -9 <pid>

# Or use different port
uvicorn app.main:app --port 8001
```
</details>

### Getting Help

- 📖 Check the [API Documentation](http://localhost:8000/docs)
- 🐛 [Open an Issue](https://github.com/yourusername/ai-interviewer/issues)
- 💬 [Discussions](https://github.com/yourusername/ai-interviewer/discussions)
- 📧 Email: your-email@example.com

---

## 📈 Roadmap

### Version 1.0 (Current)
- [x] Chat-based interviews
- [x] Voice-based interviews
- [x] Code editor integration
- [x] RAG-powered question generation
- [x] Real-time evaluation
- [x] SWOT analysis
- [x] Cheating detection
- [x] Timer functionality

### Version 1.1 (Planned)
- [ ] Multi-language support (i18n)
- [ ] Advanced analytics dashboard
- [ ] Interview recording and playback
- [ ] Custom question banks
- [ ] Batch interview scheduling
- [ ] Email notifications
- [ ] PDF report generation
- [ ] Admin panel

### Version 2.0 (Future)
- [ ] Video interview support
- [ ] Screen sharing for code review
- [ ] AI-powered resume screening
- [ ] Integration with ATS systems
- [ ] Mobile app (React Native)
- [ ] Team collaboration features
- [ ] Advanced cheating detection (browser monitoring)
- [ ] Blockchain-verified certificates

---

## 🤝 Contributing

We love contributions! Here's how you can help:

### Ways to Contribute

- 🐛 **Report Bugs**: [Open an issue](https://github.com/yourusername/ai-interviewer/issues)
- 💡 **Suggest Features**: Share your ideas
- 📝 **Improve Documentation**: Fix typos, add examples
- 🔧 **Submit Pull Requests**: Add features or fix bugs
- ⭐ **Star the Repository**: Show your support!

### Development Workflow

1. **Fork** the repository
2. **Clone** your fork: `git clone https://github.com/your-username/ai-interviewer.git`
3. **Create a branch**: `git checkout -b feature/amazing-feature`
4. **Make changes** and commit: `git commit -m 'Add amazing feature'`
5. **Push** to your fork: `git push origin feature/amazing-feature`
6. **Open a Pull Request**

### Code Style

- **Backend**: Follow PEP 8 (use `black` and `flake8`)
- **Frontend**: Follow Airbnb style guide (use ESLint)
- **Commits**: Use conventional commits format
  - `feat:` for new features
  - `fix:` for bug fixes
  - `docs:` for documentation
  - `refactor:` for code refactoring

### Testing

- Write tests for new features
- Ensure all tests pass before submitting PR
- Maintain or improve code coverage

---

## 📜 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026 AI Interview Platform

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 🙏 Acknowledgments

- **FastAPI** - Modern Python web framework
- **React** - UI library
- **Qdrant** - Vector database for RAG
- **OpenAI** - LLM and embeddings
- **Firebase** - Authentication
- **Monaco Editor** - Code editor
- **Vite** - Build tool
- All contributors and supporters!

---

## 📞 Contact

**Project Maintainer**: Your Name  
**Email**: your-email@example.com  
**GitHub**: [@yourusername](https://github.com/yourusername)  
**LinkedIn**: [Your LinkedIn](https://linkedin.com/in/yourprofile)

---

<div align="center">

### ⭐ Star this repository if you find it helpful!

**Made with ❤️ by developers, for developers**

[Report Bug](https://github.com/yourusername/ai-interviewer/issues) • [Request Feature](https://github.com/yourusername/ai-interviewer/issues) • [Documentation](https://github.com/yourusername/ai-interviewer/wiki)

</div>
