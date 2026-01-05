"""
Cognitive State Schema - The Blackboard Pattern
Represents the shared working memory accessible to all brain agents
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class Message(BaseModel):
    """Individual message in conversation history"""
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentLog(BaseModel):
    """Log entry for agent execution"""
    agent_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    input_state: str
    output: str
    further_help_required: bool
    suggested_next_agents: List[str]
    execution_time_ms: float


class CognitiveState(BaseModel):
    """
    The central Blackboard - shared cognitive workspace
    All agents read from and write to this state
    """
    # Conversation context
    history: List[Message] = Field(default_factory=list)
    
    # Current objectives and goals
    active_goals: List[str] = Field(default_factory=list)
    
    # Cached insights from previous agent executions
    cached_insights: Dict[str, Any] = Field(default_factory=dict)
    
    # Execution trace for debugging and recursive calling
    agent_logs: List[AgentLog] = Field(default_factory=list)
    
    # Current query being processed
    current_query: str = ""
    
    # Multimodal inputs (images, audio as base64 or URLs)
    sensory_inputs: Dict[str, Any] = Field(default_factory=dict)
    
    # Final synthesized response
    final_response: Optional[str] = None
    
    # Metadata
    session_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class AgentResponse(BaseModel):
    """Standard response format from any agent"""
    agent_name: str
    output: str
    further_help_required: bool
    suggested_next_agents: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class QueryRequest(BaseModel):
    """Incoming user query"""
    query: str
    session_id: Optional[str] = None
    sensory_data: Optional[Dict[str, Any]] = None
    context: Optional[Dict[str, Any]] = None


class QueryResponse(BaseModel):
    """Final response to user"""
    response: str
    session_id: str
    agents_called: List[str]
    execution_trace: List[AgentLog]
    cached_insights: Dict[str, Any]


class Fact(BaseModel):
    """A single fact to be stored in memory"""
    content: str
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class LoadMemoriesRequest(BaseModel):
    """Request to load facts into long-term memory"""
    facts: List[Fact]
    category: str = "general"


class ProcessedFact(BaseModel):
    """A processed fact with metadata"""
    id: str
    original: str
    processed: str
    metadata: Dict[str, Any]


class LoadMemoriesResponse(BaseModel):
    """Response from memory loading operation"""
    success: bool
    stored_count: int
    processed_facts: List[ProcessedFact]
    errors: List[Dict[str, Any]] = Field(default_factory=list)
