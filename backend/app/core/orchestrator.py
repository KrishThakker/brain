"""
Orchestrator - The Central Executive / Router
Manages the cognitive state and coordinates agent execution
"""
import uuid
from typing import List, Optional
from datetime import datetime
from diskcache import Cache

from app.schemas.state import CognitiveState, AgentResponse, Message
from app.agents.executive import ExecutiveAgent
from app.agents.librarian import LibrarianAgent
from app.agents.verifier import VerifierAgent
from app.agents.social import SocialAgent
from app.agents.linguistic import LinguisticAgent
from app.agents.sensory import SensoryAgent
from app.agents.motor import MotorAgent


class Orchestrator:
    """
    The central router and executive control system
    Implements the Blackboard pattern with recursive agent calling
    """
    
    def __init__(self, cache_dir: str = "./cache"):
        # Initialize cache for intermediate outputs
        self.cache = Cache(cache_dir)
        
        # Initialize all brain agents
        self.agents = {
            "ExecutiveAgent": ExecutiveAgent(),
            "LibrarianAgent": LibrarianAgent(),
            "VerifierAgent": VerifierAgent(),
            "SocialAgent": SocialAgent(),
            "LinguisticAgent": LinguisticAgent(),
            "SensoryAgent": SensoryAgent(),
            "MotorAgent": MotorAgent()
        }
        
        # Maximum recursion depth to prevent infinite loops
        self.max_recursion_depth = 10
    
    async def process_query(
        self,
        query: str,
        session_id: Optional[str] = None,
        sensory_data: Optional[dict] = None,
        context: Optional[dict] = None
    ) -> CognitiveState:
        """
        Main entry point for processing a user query
        Orchestrates the multi-agent system using the Blackboard pattern
        """
        # Initialize or retrieve cognitive state
        if not session_id:
            session_id = str(uuid.uuid4())
        
        state = self._initialize_state(session_id, query, sensory_data, context)
        
        # Add user message to history
        state.history.append(Message(role="user", content=query))
        
        # Step 1: Route to initial agent(s)
        initial_agents = await self._route_initial_agents(state)
        
        # Step 2: Execute agents recursively
        await self._recursive_agent_execution(state, initial_agents, depth=0)
        
        # Step 3: Ensure final response is generated
        if not state.final_response:
            # Force linguistic agent to synthesize final response
            await self._execute_agent("LinguisticAgent", state)
        
        # Step 4: Add assistant response to history
        if state.final_response:
            state.history.append(Message(role="assistant", content=state.final_response))
        
        # Step 5: Auto-extract and store memories from conversation
        await self._auto_extract_memories(state)
        
        # Update timestamp
        state.updated_at = datetime.utcnow()
        
        # Cache the final state
        self.cache.set(f"state_{session_id}", state.dict(), expire=3600)
        
        return state
    
    async def _auto_extract_memories(self, state: CognitiveState):
        """
        Automatically extract facts and store conversation memory
        """
        try:
            from app.services.auto_memory import auto_memory_extractor
            result = await auto_memory_extractor.extract_from_conversation(state)
            
            if result.get("success"):
                print(f"✓ Auto-extracted {result.get('facts_extracted', 0)} facts from conversation")
        except Exception as e:
            print(f"WARNING: Auto memory extraction failed: {e}")
    
    def _initialize_state(
        self,
        session_id: str,
        query: str,
        sensory_data: Optional[dict],
        context: Optional[dict]
    ) -> CognitiveState:
        """
        Initialize or retrieve cognitive state from cache
        """
        # Try to retrieve existing state
        cached_state = self.cache.get(f"state_{session_id}")
        
        if cached_state:
            state = CognitiveState(**cached_state)
            state.current_query = query
        else:
            state = CognitiveState(
                session_id=session_id,
                current_query=query,
                sensory_inputs=sensory_data or {}
            )
        
        return state
    
    async def _route_initial_agents(self, state: CognitiveState) -> List[str]:
        """
        Determine which agent(s) should be called first
        Uses heuristics and the Executive Agent for routing
        """
        # Check for sensory inputs
        if state.sensory_inputs:
            return ["SensoryAgent"]
        
        # For most queries, start with Executive for planning
        # Then Social for intent understanding
        return ["ExecutiveAgent", "SocialAgent"]
    
    async def _recursive_agent_execution(
        self,
        state: CognitiveState,
        agent_names: List[str],
        depth: int
    ):
        """
        Recursively execute agents based on their suggestions
        Implements the core non-linear reasoning flow
        """
        # Prevent infinite recursion
        if depth >= self.max_recursion_depth:
            print(f"WARNING: Max recursion depth ({self.max_recursion_depth}) reached")
            return
        
        # Track which agents have been called to avoid duplicates in same iteration
        called_in_iteration = set()
        next_agents_to_call = []
        
        # Execute each agent in the current batch
        for agent_name in agent_names:
            if agent_name in called_in_iteration:
                continue
            
            # Execute the agent
            response = await self._execute_agent(agent_name, state)
            called_in_iteration.add(agent_name)
            
            # Cache intermediate output
            cache_key = f"{state.session_id}_{agent_name}_{depth}"
            self.cache.set(cache_key, response.dict(), expire=3600)
            
            # Collect next agents if further help is needed
            if response.further_help_required and response.suggested_next_agents:
                for next_agent in response.suggested_next_agents:
                    # Normalize agent name
                    if not next_agent.endswith("Agent"):
                        next_agent = f"{next_agent}Agent"
                    
                    # Only add if not already called in this session
                    agent_called_count = sum(
                        1 for log in state.agent_logs if log.agent_name == next_agent
                    )
                    
                    # Limit each agent to 2 calls per session to prevent loops
                    if agent_called_count < 2 and next_agent not in called_in_iteration:
                        next_agents_to_call.append(next_agent)
        
        # Recursively call next agents
        if next_agents_to_call:
            await self._recursive_agent_execution(
                state,
                list(set(next_agents_to_call)),  # Remove duplicates
                depth + 1
            )
    
    async def _execute_agent(self, agent_name: str, state: CognitiveState) -> AgentResponse:
        """
        Execute a specific agent and log the result
        """
        # Get the agent
        agent = self.agents.get(agent_name)
        
        if not agent:
            # Return error response
            return AgentResponse(
                agent_name=agent_name,
                output=f"Error: Agent {agent_name} not found",
                further_help_required=False,
                suggested_next_agents=[]
            )
        
        # Execute the agent (this also logs to state)
        response = await agent.execute_and_log(state)
        
        return response
    
    def get_cached_state(self, session_id: str) -> Optional[CognitiveState]:
        """
        Retrieve a cached cognitive state
        """
        cached = self.cache.get(f"state_{session_id}")
        if cached:
            return CognitiveState(**cached)
        return None
    
    def clear_cache(self, session_id: Optional[str] = None):
        """
        Clear cache for a specific session or all sessions
        """
        if session_id:
            self.cache.delete(f"state_{session_id}")
        else:
            self.cache.clear()


# Singleton instance
orchestrator = Orchestrator()
