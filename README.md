# Pet Health Q&A System

AI-powered pet health question answering system with risk classification and safety guardrails.

## Tech Stack

- Python 3.10+
- FastAPI
- Groq API (Llama 3.3 70B)
- Pydantic for data validation

## Setup

1. Clone and install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
GROQ_API_KEY=your_api_key_here
LOG_LEVEL=INFO
```

Get free API key at: https://console.groq.com

## Run

```bash
python -m uvicorn src.web_app:app --host 127.0.0.1 --port 8000 --reload
```

Open: http://127.0.0.1:8000

## How it Works

1. **Risk Classification**: Rule-based keyword detection
   - General Information (green)
   - Professional Consultation (yellow)
   - Potentially Urgent (red)

2. **Guardrails**: Risk-appropriate LLM prompts prevent harmful advice

3. **Response**: AI-generated answer + disclaimer based on risk level

## Project Structure

```
src/
  ├── models.py              # Pydantic models
  ├── risk_classifier.py     # Keyword-based risk detection
  ├── guardrails.py          # LLM prompt constraints
  ├── llm_service.py         # Groq API integration
  ├── response_formatter.py  # Output formatting
  ├── pet_health_system.py   # Main orchestrator
  ├── cli.py                 # CLI interface
  └── web_app.py             # FastAPI server

static/
  ├── index.html             # Web UI
  ├── styles.css
  └── app.js
```

## API Endpoint

```bash
POST /api/query
Content-Type: application/json

{
  "query": "Can dogs eat chocolate?"
}
```

## Notes

- Never provides diagnosis or treatment
- All responses include appropriate disclaimers
- Conservative risk escalation (when in doubt, escalate)
- Free tier: 14,400 requests/day via Groq
