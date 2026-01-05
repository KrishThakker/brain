# Quick Start Guide

## Prerequisites
- Python 3.8+
- Google API Key (for Gemini)
- Pinecone API Key (optional, for memory features)

## Setup in 3 Steps

### 1 Configure API Keys
Edit the `.env` file:
```bash
GOOGLE_API_KEY=your_actual_google_api_key
PINECONE_API_KEY=your_actual_pinecone_key  # Optional
```

### 2 Start the Server
```bash
./start.sh
```

Or manually:
```bash
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 3 Test the System
```bash
# In a new terminal
python test_system.py
```

## Quick API Examples

### Simple Query
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is machine learning?"}'
```

### Check Available Agents
```bash
curl "http://localhost:8000/agents"
```

### View API Documentation
Open in browser: `http://localhost:8000/docs`

## How Agents Work Together

```
User Query
    ↓
Orchestrator (Router)
    ↓
ExecutiveAgent (Plans approach)
    ↓
SocialAgent (Understands intent)
    ↓
LibrarianAgent (Retrieves knowledge)
    ↓
VerifierAgent (Checks accuracy)
    ↓
LinguisticAgent (Synthesizes response)
    ↓
Final Response
```

Each agent can suggest which agents to call next, creating a dynamic, non-linear reasoning flow.

## Customization

### Add Custom System Prompts
Edit any agent file (e.g., `app/agents/executive.py`):
```python
def __init__(self):
    system_prompt = "You are an expert strategic planner..."
    super().__init__(name="ExecutiveAgent", system_prompt=system_prompt)
```

### Adjust Recursion Depth
Edit `app/core/orchestrator.py`:
```python
self.max_recursion_depth = 10  # Change this value
```

## Monitoring

Watch the console output to see:
- Which agents are being called
- Execution times
- Recursive calling patterns
- Cached insights

## Troubleshooting

**Server won't start?**
- Check Python version: `python --version` (need 3.8+)
- Verify dependencies: `pip install -r requirements.txt`

**No responses from agents?**
- Verify `GOOGLE_API_KEY` in `.env`
- Check API quota/billing

**Pinecone errors?**
- Memory service runs in mock mode if Pinecone not configured
- Add `PINECONE_API_KEY` to enable full RAG features

## Learn More

See `README.md` for complete documentation.
