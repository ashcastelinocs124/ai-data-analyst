# AI Data Analyst

An autonomous AI data analyst that ingests files (CSV, Excel, PowerPoint, PDF), analyzes data using a two-agent system, and answers follow-up questions.

## Setup

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=sk-your-key-here
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000
