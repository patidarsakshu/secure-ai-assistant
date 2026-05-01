# Secure AI Insights Assistant

AI-powered analytics assistant for StreamVision Entertainment built with FastAPI + React + Groq (Llama 3).

## Features
- Chat with your data using natural language
- Queries SQL database, CSV files, and PDF reports
- Live analytics dashboard with bar charts
- Query history and genre/year filters
- Tool trace to show which data sources were used

## Architecture
- **Frontend**: React + Vite (port 5173)
- **Backend**: Python FastAPI (port 8000)
- **Database**: SQLite loaded from CSV files
- **AI**: Groq API (Llama 3 8B) — free tier
- **Documents**: Internal PDF/text reports

## Setup

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn pandas python-dotenv requests PyMuPDF python-multipart aiofiles groq
cp .env.example .env  # add your GROQ_API_KEY
python3 generate_data.py
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Data Sources
| Source | Details |
|--------|---------|
| SQL Database | movies, viewers, watch_activity, reviews, marketing_spend, regional_performance |
| PDF Reports | quarterly_executive_report, campaign_performance_summary, audience_behavior_report |

## Example Questions
1. Which titles performed best in 2025?
2. Why is Stellar Run trending recently?
3. Compare Dark Orbit vs Last Kingdom
4. Which city had the strongest engagement?
5. What explains weak comedy performance?
6. What recommendations for leadership?
