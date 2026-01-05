"""
Auto Memory Extraction Service
Automatically extracts and stores facts from conversations
"""
import os
import uuid
from typing import List, Dict, Any
from datetime import datetime
import google.generativeai as genai
from dotenv import load_dotenv

from app.schemas.state import CognitiveState
from app.services.memory_loader import memory_loader

load_dotenv()


class AutoMemoryExtractor:
    """
    Extracts facts from conversations and stores them automatically
    """
    
    def __init__(self):
        google_key = os.getenv("GOOGLE_API_KEY")
        if google_key and google_key != "your_google_api_key_here":
            genai.configure(api_key=google_key)
            self.model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-3-flash"))
            print("✓ Auto Memory Extractor initialized")
        else:
            self.model = None
            print("WARNING: Auto Memory Extractor not configured")
    
    async def extract_from_conversation(
        self,
        state: CognitiveState
    ) -> Dict[str, Any]:
        """
        Extract facts from a conversation and store them
        
        Args:
            state: The cognitive state containing conversation history
        
        Returns:
            Dictionary with extraction results
        """
        if not self.model:
            return {"success": False, "error": "Gemini not configured"}
        
        # Build conversation context
        conversation_text = self._build_conversation_context(state)
        
        if not conversation_text:
            return {"success": False, "error": "No conversation to extract from"}
        
        # Extract facts using Gemini
        facts = await self._extract_facts_with_gemini(conversation_text, state)
        
        if not facts:
            return {
                "success": True,
                "facts_extracted": 0,
                "message": "No new facts to store"
            }
        
        # Store extracted facts
        result = await memory_loader.process_and_store_facts(
            facts=facts,
            category="conversation_memory"
        )
        
        # Also store the full conversation as episodic memory
        await self._store_conversation_memory(state)
        
        return {
            "success": result["success"],
            "facts_extracted": result["stored_count"],
            "conversation_stored": True,
            "details": result
        }
    
    def _build_conversation_context(self, state: CognitiveState) -> str:
        """Build conversation text from history"""
        if not state.history:
            return ""
        
        lines = []
        for msg in state.history:
            lines.append(f"{msg.role}: {msg.content}")
        
        return "\n".join(lines)
    
    async def _extract_facts_with_gemini(
        self,
        conversation: str,
        state: CognitiveState
    ) -> List[Dict[str, Any]]:
        """
        Extract factual information from conversation
        """
        prompt = f"""You are a memory extraction system. Analyze the following conversation and extract important facts that should be remembered for future interactions.

Conversation:
{conversation}

Instructions:
1. Extract ONLY factual information (not opinions or temporary states)
2. Focus on:
   - User preferences, interests, background
   - Important facts mentioned in the conversation
   - Decisions or conclusions reached
   - Context that would be useful in future conversations
3. Ignore:
   - Greetings and pleasantries
   - Temporary states ("I'm tired today")
   - Questions without answers
   - Trivial details

Output Format:
Return a JSON array of facts. Each fact should have a "content" field.

Example:
[
  {{"content": "User is interested in machine learning"}},
  {{"content": "User prefers Python for data science projects"}},
  {{"content": "The Eiffel Tower was built in 1889"}}
]

If there are no significant facts to extract, return an empty array: []

Now extract facts from the conversation above and return ONLY the JSON array:"""

        try:
            response = await self.model.generate_content_async(
                prompt,
                generation_config={"temperature": 0.2}
            )
            
            response_text = response.text.strip()
            
            # Parse JSON
            import json
            
            # Remove markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            facts = json.loads(response_text)
            
            # Ensure it's a list
            if not isinstance(facts, list):
                return []
            
            # Add metadata
            for fact in facts:
                if "metadata" not in fact:
                    fact["metadata"] = {}
                fact["metadata"]["session_id"] = state.session_id
                fact["metadata"]["extracted_at"] = datetime.utcnow().isoformat()
                fact["metadata"]["source"] = "auto_extraction"
            
            return facts
        
        except Exception as e:
            print(f"Error extracting facts: {e}")
            return []
    
    async def _store_conversation_memory(self, state: CognitiveState):
        """
        Store the full conversation as episodic memory
        """
        from app.services.memory import memory_service
        
        # Build conversation summary
        conversation_text = self._build_conversation_context(state)
        
        # Create a summary for better retrieval
        summary_prompt = f"""Summarize this conversation in 2-3 sentences:

{conversation_text}

Summary:"""
        
        try:
            response = await self.model.generate_content_async(
                summary_prompt,
                generation_config={"temperature": 0.3}
            )
            summary = response.text.strip()
        except:
            summary = f"Conversation from session {state.session_id}"
        
        # Store conversation with summary
        memory_id = f"conv_{state.session_id}"
        
        metadata = {
            "type": "conversation",
            "session_id": state.session_id,
            "timestamp": datetime.utcnow().isoformat(),
            "message_count": len(state.history),
            "agents_involved": ",".join(list(set(log.agent_name for log in state.agent_logs))),
            "summary": summary[:500],  # Limit length
            "full_conversation": conversation_text[:1000]  # Limit length[:1000]  # Limit length
        }
        
        # Store using the summary as the searchable text
        await memory_service.store_memory(
            memory_id=memory_id,
            text=summary,
            metadata=metadata
        )


# Singleton instance
auto_memory_extractor = AutoMemoryExtractor()
