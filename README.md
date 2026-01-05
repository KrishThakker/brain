# Biologically-Inspired Multi-Agent Brain System

An artificial person powered by brain-inspired architecture. This system uses **7 specialized agents** (modeled after brain regions) that recursively collaborate to process queries, learn from conversations, and build long-term memories.

## What Makes This Special

This isn't a chatbot - it's an **artificial cognitive system** that:
- **Thinks non-linearly** - agents dynamically route to each other based on need
- **Remembers everything** - auto-extracts facts from conversations and stores them
- **Finds patterns** - consolidates memories like the brain does during sleep
- **Streams thoughts** - watch agents work in real-time
- **Grows over time** - builds knowledge and understanding through interactions

---

## Architecture

### The 7 Brain Agents

| Agent | Brain Region | Function |
|-------|-------------|----------|
| **ExecutiveAgent** | Frontoparietal Network | Planning, goal decomposition, coordination |
| **LibrarianAgent** | Hippocampus | Memory retrieval, RAG with Pinecone |
| **VerifierAgent** | Salience Network | Fact-checking, quality assurance |
| **SocialAgent** | Theory of Mind | Intent understanding, emotional context |
| **LinguisticAgent** | Broca's Area | Language production, response synthesis |
| **SensoryAgent** | Occipital Cortex | Multimodal processing (images, audio) |
| **MotorAgent** | Basal Ganglia | Action execution, tool calling |

### How It Works

1. **User sends query** → Orchestrator initializes CognitiveState (working memory)
2. **ExecutiveAgent** creates execution plan, suggests which agents to call
3. **Agents recursively collaborate** - each can request help from others
4. **LinguisticAgent** synthesizes final response
5. **Auto-extraction** stores facts + conversation in Pinecone
6. **Dream consolidation** (periodic) finds patterns across memories

---

## Setup

### 1. Install Dependencies

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure API Keys

Edit `.env`:

```env
# Required for reasoning
GOOGLE_API_KEY=your_google_api_key_here

# Required for embeddings
OPENAI_API_KEY=your_openai_api_key_here

# Required for memory storage
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=cognitive-memory

# Model configuration
GEMINI_MODEL=gemini-3-flash
```

### 3. Start the Server

```bash
./start.sh
# or manually:
uvicorn app.main:app --reload
```

Server runs at `http://localhost:8000`

---

## API Endpoints

### Core Query Processing

**POST `/query`** - Process a query through the multi-agent system
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Explain quantum computing"}'
```

**POST `/query/stream`** - Streaming version (real-time agent activity)
```javascript
const eventSource = new EventSource('/query/stream');
eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data.agent_name, data.output);
};
```

### Memory Management

**POST `/memory/load`** - Manually load facts into long-term memory
```bash
curl -X POST "http://localhost:8000/memory/load" \
  -H "Content-Type: application/json" \
  -d '{
    "facts": [
      {"content": "Paris is the capital of France"},
      {"content": "Python is great for data science"}
    ],
    "category": "general"
  }'
```

**POST `/memory/consolidate`** - Run dream consolidation (find patterns)
```bash
curl -X POST "http://localhost:8000/memory/consolidate?time_window_hours=24"
```

### Session Management

**GET `/session/{session_id}`** - Retrieve conversation history
**DELETE `/session/{session_id}`** - Clear session cache
**GET `/agents`** - List all brain agents
**POST `/cache/clear`** - Clear all cached states

---

## Memory System

### Auto Memory Extraction

After **every conversation**, the system automatically:
1. Extracts factual information using Gemini
2. Generates embeddings with OpenAI text-embedding-3-small (1536 dims)
3. Stores in Pinecone vector database
4. Saves full conversation as episodic memory

**Example:**
- User: "I love Python for data science"
- Auto-extracted: `"User prefers Python for data science projects"`
- Stored with metadata: session_id, timestamp, source

### Manual Memory Loading

Load facts directly:
```json
{
  "facts": [
    {"content": "The Eiffel Tower was built in 1889"},
    {"content": "Tokyo has over 13 million people"}
  ],
  "category": "world_facts"
}
```

Gemini processes each fact (may split or enrich), then stores with embeddings.

### Dream Consolidation

Periodically run consolidation to:
- Find patterns across memories
- Identify themes and connections
- Create meta-memories (higher-level insights)
- Detect user preferences and knowledge gaps

**Run nightly:**
```bash
curl -X POST "http://localhost:8000/memory/consolidate?time_window_hours=24"
```

---

## Best Use Cases

**Excellent for:**
- Complex reasoning: "Explain quantum entanglement and its applications"
- Multi-step problems: "Plan a trip to Japan considering budget and culture"
- Context-heavy queries: "Based on what we discussed, what should I do?"
- Conversational AI: "Why do people procrastinate?" (understands intent)

**Not ideal for:**
- Simple calculations: "What's 2+2?" (overkill)
- Single-fact lookups: "Capital of France?" (unless you want reasoning)

**Sweet spot:**
- Questions requiring multiple cognitive functions
- Tasks needing planning + memory + verification
- Conversational queries with implicit context
- Problems requiring theory of mind

---

## System Prompts

Each agent has a `system_prompt` variable (currently empty). Customize them in:

- `app/agents/executive.py` (line 20)
- `app/agents/librarian.py` (line 20)
- `app/agents/verifier.py` (line 20)
- `app/agents/social.py` (line 20)
- `app/agents/linguistic.py` (line 20)
- `app/agents/sensory.py` (line 20)
- `app/agents/motor.py` (line 20)

**Example:**
```python
system_prompt = """You are the Executive Agent, a strategic planner.
You excel at breaking down complex problems into actionable steps.
Be decisive, structured, and goal-oriented."""
```

---

## Tech Stack

- **FastAPI** - Web framework
- **Gemini 3 Flash** - All reasoning and fact processing
- **OpenAI text-embedding-3-small** - Vector embeddings (1536 dims)
- **Pinecone** - Vector database for long-term memory
- **Pydantic v2** - Data validation
- **diskcache** - Intermediate result caching

---

## Key Features

✅ **Non-linear reasoning** - Agents recursively call each other  
✅ **Auto memory extraction** - Learns from every conversation  
✅ **Conversation history** - Full episodic memory  
✅ **Dream consolidation** - Finds patterns like the brain during sleep  
✅ **Streaming responses** - Real-time agent activity  
✅ **RAG support** - Semantic memory retrieval  
✅ **Multimodal ready** - Can process images/audio (SensoryAgent)  
✅ **Type-safe** - Pydantic models throughout  
✅ **Fully async** - Non-blocking I/O  

---

## Safety Features

- **Recursion depth limiting** - Prevents infinite agent loops (max 10)
- **Agent call limiting** - Each agent max 2 calls per session
- **Tool execution safety** - MotorAgent requires explicit authorization
- **Error handling** - Graceful degradation on failures

---

## Monitoring

Each query produces:
- **Agent logs** - Full trace of which agents were called
- **Execution times** - Performance metrics per agent
- **Cached insights** - Key information extracted
- **Conversation history** - Full context across sessions

---

## Development

### Project Structure

```
backend/
├── app/
│   ├── main.py                    # FastAPI app & routes
│   ├── core/
│   │   └── orchestrator.py        # Central router
│   ├── agents/                    # 7 brain agents
│   │   ├── base.py
│   │   ├── executive.py
│   │   ├── librarian.py
│   │   ├── verifier.py
│   │   ├── social.py
│   │   ├── linguistic.py
│   │   ├── sensory.py
│   │   └── motor.py
│   ├── services/
│   │   ├── memory.py              # Pinecone integration
│   │   ├── memory_loader.py       # Manual fact loading
│   │   ├── auto_memory.py         # Auto extraction
│   │   └── dream.py               # Consolidation
│   └── schemas/
│       └── state.py               # Pydantic models
├── .env                           # API keys
├── requirements.txt
└── start.sh                       # Startup script
```

### Adding New Agents

1. Create file in `app/agents/`
2. Inherit from `BaseAgent`
3. Implement `async call(state: CognitiveState)`
4. Register in orchestrator's agent dictionary

---

## Roadmap

**Implemented:**
- ✅ 7 brain-inspired agents
- ✅ Non-linear recursive reasoning
- ✅ Auto memory extraction
- ✅ Conversation storage
- ✅ Dream consolidation
- ✅ Streaming responses

**Future Enhancements:**
- Persistent personality configuration
- Emotional intelligence & empathy
- Proactive behavior (initiate conversations)
- Reflection agent (meta-cognition)
- Multi-modal enhancement (actual image/audio processing)
- Tool execution (web search, calculations)

---

## API Documentation

Interactive API docs available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

Built with brain-inspired architecture to create an artificial person that learns, remembers, and grows. 🧠✨
