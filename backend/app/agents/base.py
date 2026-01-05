"""
Base Agent Class
All brain agents inherit from this foundation
"""
import os
import time
from abc import ABC, abstractmethod
from typing import Optional
import google.generativeai as genai
from dotenv import load_dotenv

from app.schemas.state import CognitiveState, AgentResponse

load_dotenv()


class BaseAgent(ABC):
    """
    Abstract base class for all cognitive agents
    Each agent represents a specialized brain region or function
    """
    
    def __init__(self, name: str, system_prompt: str = ""):
        self.name = name
        self.system_prompt = system_prompt
        
        # Configure Gemini
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-3-flash")
        self.model = genai.GenerativeModel(self.model_name)
    
    @abstractmethod
    async def call(self, state: CognitiveState) -> AgentResponse:
        """
        Execute the agent's specialized function
        Must be implemented by all subclasses
        
        Args:
            state: The shared cognitive state (blackboard)
        
        Returns:
            AgentResponse with output and routing information
        """
        pass
    
    async def _generate_response(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Call Gemini with the given prompt
        """
        try:
            generation_config = {
                "temperature": temperature,
            }
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens
            
            response = await self.model.generate_content_async(
                prompt,
                generation_config=generation_config
            )
            
            return response.text
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _build_context_from_state(self, state: CognitiveState) -> str:
        """
        Extract relevant context from cognitive state
        """
        context_parts = []
        
        # Add current query
        if state.current_query:
            context_parts.append(f"Current Query: {state.current_query}")
        
        # Add recent history (last 5 messages)
        if state.history:
            context_parts.append("\nRecent Conversation:")
            for msg in state.history[-5:]:
                context_parts.append(f"{msg.role}: {msg.content}")
        
        # Add active goals
        if state.active_goals:
            context_parts.append(f"\nActive Goals: {', '.join(state.active_goals)}")
        
        # Add cached insights
        if state.cached_insights:
            context_parts.append("\nCached Insights:")
            for key, value in state.cached_insights.items():
                context_parts.append(f"- {key}: {value}")
        
        # Add recent agent logs
        if state.agent_logs:
            context_parts.append("\nRecent Agent Executions:")
            for log in state.agent_logs[-3:]:
                context_parts.append(f"- {log.agent_name}: {log.output[:100]}...")
        
        return "\n".join(context_parts)
    
    async def execute_and_log(self, state: CognitiveState) -> AgentResponse:
        """
        Execute agent and automatically log to cognitive state
        """
        start_time = time.time()
        
        # Call the agent's implementation
        response = await self.call(state)
        
        # Calculate execution time
        execution_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Create log entry
        from app.schemas.state import AgentLog
        log_entry = AgentLog(
            agent_name=self.name,
            input_state=state.current_query,
            output=response.output,
            further_help_required=response.further_help_required,
            suggested_next_agents=response.suggested_next_agents,
            execution_time_ms=execution_time
        )
        
        # Append to state
        state.agent_logs.append(log_entry)
        
        return response
