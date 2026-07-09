# Cyber Resilience Digital Twin Agent

AI-powered agent for cyber resilience analysis using digital twin technology.

## Structure

```
cyber-resilience-agent/
├── backend/          # Python FastAPI + LangGraph API
│   ├── app/
│   │   ├── agent/    # Agent definition & orchestration
│   │   ├── tools/    # Agent tools
│   │   ├── api/      # FastAPI routes
│   │   ├── models/   # Pydantic schemas
│   │   ├── data/     # Data layer & persistence
│   │   └── graph/    # NetworkX graph models
│   ├── main.py       # Entry point
│   └── requirements.txt
├── frontend/         # Next.js + React Flow UI
│   ├── app/          # App router pages
│   ├── components/   # React components & shadcn/ui
│   ├── lib/          # Utilities & helpers
│   └── public/       # Static assets
└── README.md
```

## Getting Started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```
