"""
FastAPI Main Application
Entry point for the Biologically-Inspired Multi-Agent Brain System
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
import uvicorn
import json
import asyncio

from app.schemas.state import (
    QueryRequest, 
    QueryResponse,
    LoadMemoriesRequest,
    LoadMemoriesResponse
)
from app.core.orchestrator import orchestrator
from app.services.memory_loader import memory_loader
from app.services.dream import dream_consolidator


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup
    print("Initializing Biologically-Inspired Multi-Agent Brain...")
    print(f"Loaded {len(orchestrator.agents)} specialized agents")
    print("System ready")
    
    yield
    
    # Shutdown
    print("Shutting down gracefully...")
    orchestrator.clear_cache()
    print("Shutdown complete")


# Initialize FastAPI app
app = FastAPI(
    title="Biologically-Inspired Multi-Agent Brain",
    description="A modular agentic system using Gemini 3 Flash with non-linear reasoning",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """
    Health check endpoint
    """
    return {
        "status": "online",
        "system": "Biologically-Inspired Multi-Agent Brain",
        "agents": list(orchestrator.agents.keys()),
        "version": "1.0.0"
    }


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Main endpoint for processing user queries
    
    The system will:
    1. Initialize or retrieve cognitive state
    2. Route to appropriate agents
    3. Execute agents recursively based on their suggestions
    4. Synthesize a final response
    """
    try:
        # Process the query through the orchestrator
        state = await orchestrator.process_query(
            query=request.query,
            session_id=request.session_id,
            sensory_data=request.sensory_data,
            context=request.context
        )
        
        # Build response
        response = QueryResponse(
            response=state.final_response or "Unable to generate response",
            session_id=state.session_id,
            agents_called=[log.agent_name for log in state.agent_logs],
            execution_trace=state.agent_logs,
            cached_insights=state.cached_insights
        )
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.get("/session/{session_id}")
async def get_session(session_id: str):
    """
    Retrieve the cognitive state for a specific session
    """
    state = orchestrator.get_cached_state(session_id)
    
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": state.session_id,
        "history": state.history,
        "active_goals": state.active_goals,
        "cached_insights": state.cached_insights,
        "agents_called": [log.agent_name for log in state.agent_logs],
        "created_at": state.created_at,
        "updated_at": state.updated_at
    }


@app.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """
    Clear the cache for a specific session
    """
    orchestrator.clear_cache(session_id)
    return {"status": "cleared", "session_id": session_id}


@app.get("/agents")
async def list_agents():
    """
    List all available brain agents and their roles
    """
    agents_info = {
        "ExecutiveAgent": {
            "brain_region": "Frontoparietal Network",
            "function": "High-level planning and goal decomposition"
        },
        "LibrarianAgent": {
            "brain_region": "Hippocampus",
            "function": "Long-term memory retrieval and RAG"
        },
        "VerifierAgent": {
            "brain_region": "Salience Network",
            "function": "Fact checking and quality assurance"
        },
        "SocialAgent": {
            "brain_region": "Theory of Mind Network",
            "function": "User intent and context understanding"
        },
        "LinguisticAgent": {
            "brain_region": "Broca's Area",
            "function": "Language production and synthesis"
        },
        "SensoryAgent": {
            "brain_region": "Occipital Cortex",
            "function": "Multimodal input processing"
        },
        "MotorAgent": {
            "brain_region": "Basal Ganglia",
            "function": "Action execution and tool calling"
        }
    }
    
    return agents_info


@app.post("/cache/clear")
async def clear_all_cache():
    """
    Clear all cached states (admin endpoint)
    """
    orchestrator.clear_cache()
    return {"status": "all_cache_cleared"}


@app.post("/memory/load", response_model=LoadMemoriesResponse)
async def load_memories(request: LoadMemoriesRequest):
    """
    Load facts into long-term memory
    
    This endpoint:
    1. Accepts a list of facts (JSON objects with 'content' field)
    2. Processes each fact through Gemini (may split or enrich)
    3. Generates embeddings using OpenAI text-embedding-3-small
    4. Stores in Pinecone vector database
    
    Example request:
    {
        "facts": [
            {"content": "Paris is the capital of France"},
            {"content": "The Eiffel Tower was built in 1889", "metadata": {"category": "landmarks"}}
        ],
        "category": "geography"
    }
    """
    try:
        # Convert Pydantic models to dicts for processing
        facts_list = [fact.model_dump() for fact in request.facts]
        
        # Process and store facts
        result = await memory_loader.process_and_store_facts(
            facts=facts_list,
            category=request.category
        )
        
        # Convert to response model
        return LoadMemoriesResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Memory loading error: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

@app.post("/query/stream")
async def process_query_stream(request: QueryRequest):
    """
    Streaming version of query endpoint - shows agent activity in real-time
    """
    async def event_generator():
        try:
            yield f"data: {json.dumps({'type': 'start', 'message': 'Processing query...'})}\n\n"
            
            state = await orchestrator.process_query(
                query=request.query,
                session_id=request.session_id,
                sensory_data=request.sensory_data,
                context=request.context
            )
            
            for log in state.agent_logs:
                event_data = {
                    "type": "agent",
                    "agent_name": log.agent_name,
                    "output": log.output[:200] + "..." if len(log.output) > 200 else log.output,
                    "execution_time_ms": log.execution_time_ms
                }
                yield f"data: {json.dumps(event_data)}\n\n"
                await asyncio.sleep(0.1)
            
            final_event = {
                "type": "complete",
                "response": state.final_response,
                "session_id": state.session_id
            }
            yield f"data: {json.dumps(final_event)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )


@app.post("/memory/consolidate")
async def consolidate_memories(time_window_hours: int = 24):
    """
    Dream/Consolidation - analyzes memories to find patterns
    """
    try:
        result = await dream_consolidator.consolidate_memories(time_window_hours)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Consolidation error: {str(e)}")

