"""
Dream/Consolidation Service
Background process for memory consolidation and pattern finding
"""
import os
import asyncio
from typing import List, Dict, Any
from datetime import datetime, timedelta
import google.generativeai as genai
from dotenv import load_dotenv

from app.services.memory import memory_service

load_dotenv()


class DreamConsolidator:
    """
    Consolidates memories, finds patterns, and strengthens important connections
    Inspired by sleep/dream consolidation in the human brain
    """
    
    def __init__(self):
        google_key = os.getenv("GOOGLE_API_KEY")
        if google_key and google_key != "your_google_api_key_here":
            genai.configure(api_key=google_key)
            self.model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-3-flash"))
            print("✓ Dream Consolidator initialized")
        else:
            self.model = None
            print("WARNING: Dream Consolidator not configured")
    
    async def consolidate_memories(
        self,
        time_window_hours: int = 24
    ) -> Dict[str, Any]:
        """
        Consolidate memories from the past time window
        
        Args:
            time_window_hours: How far back to look for memories
        
        Returns:
            Consolidation results
        """
        if not self.model:
            return {"success": False, "error": "Gemini not configured"}
        
        print(f"🌙 Starting dream consolidation for last {time_window_hours} hours...")
        
        # Step 1: Retrieve recent memories
        recent_memories = await self._get_recent_memories(time_window_hours)
        
        if not recent_memories:
            return {
                "success": True,
                "message": "No recent memories to consolidate",
                "patterns_found": 0
            }
        
        # Step 2: Find patterns and connections
        patterns = await self._find_patterns(recent_memories)
        
        # Step 3: Create meta-memories (insights from patterns)
        meta_memories = await self._create_meta_memories(patterns)
        
        # Step 4: Store meta-memories
        stored_count = 0
        for meta_memory in meta_memories:
            success = await memory_service.store_memory(
                memory_id=f"meta_{datetime.utcnow().timestamp()}_{stored_count}",
                text=meta_memory["content"],
                metadata={
                    "type": "meta_memory",
                    "created_at": datetime.utcnow().isoformat(),
                    "source": "dream_consolidation",
                    "pattern_type": meta_memory.get("pattern_type", "unknown"),
                    "confidence": meta_memory.get("confidence", 0.5)
                }
            )
            if success:
                stored_count += 1
        
        print(f"✓ Dream consolidation complete: {stored_count} meta-memories created")
        
        return {
            "success": True,
            "memories_analyzed": len(recent_memories),
            "patterns_found": len(patterns),
            "meta_memories_created": stored_count,
            "patterns": patterns
        }
    
    async def _get_recent_memories(self, hours: int) -> List[Dict[str, Any]]:
        """
        Retrieve memories from the past N hours
        Note: This is a simplified version - in production, you'd filter by timestamp
        """
        # For now, retrieve a sample of recent memories
        # In production, you'd query Pinecone with timestamp filters
        try:
            # Get a diverse sample by querying different topics
            topics = ["conversation", "facts", "user preferences", "knowledge"]
            all_memories = []
            
            for topic in topics:
                memories = await memory_service.retrieve_memories(
                    query=topic,
                    top_k=10
                )
                all_memories.extend(memories)
            
            # Deduplicate by ID
            unique_memories = {m["id"]: m for m in all_memories}.values()
            
            return list(unique_memories)
        except Exception as e:
            print(f"Error retrieving recent memories: {e}")
            return []
    
    async def _find_patterns(self, memories: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Use Gemini to find patterns across memories
        """
        if not memories:
            return []
        
        # Build memory context
        memory_texts = []
        for i, mem in enumerate(memories[:20], 1):  # Limit to 20 for context window
            memory_texts.append(f"{i}. {mem['text']}")
        
        memories_str = "\n".join(memory_texts)
        
        prompt = f"""You are analyzing a collection of memories to find patterns and connections.

Memories:
{memories_str}

Task:
Analyze these memories and identify:
1. Recurring themes or topics
2. Connections between seemingly unrelated memories
3. User preferences or patterns
4. Knowledge gaps or contradictions
5. Important insights that emerge from combining multiple memories

Output Format:
Return a JSON array of patterns. Each pattern should have:
- "pattern_type": (theme/connection/preference/gap/insight)
- "description": Brief description of the pattern
- "related_memories": Array of memory numbers involved
- "confidence": 0.0 to 1.0

Example:
[
  {{
    "pattern_type": "theme",
    "description": "Strong interest in machine learning and AI",
    "related_memories": [1, 3, 7],
    "confidence": 0.9
  }}
]

Return ONLY the JSON array:"""

        try:
            response = await self.model.generate_content_async(
                prompt,
                generation_config={"temperature": 0.4}
            )
            
            response_text = response.text.strip()
            
            # Parse JSON
            import json
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            patterns = json.loads(response_text)
            
            if not isinstance(patterns, list):
                return []
            
            return patterns
        
        except Exception as e:
            print(f"Error finding patterns: {e}")
            return []
    
    async def _create_meta_memories(self, patterns: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Create higher-level memories from patterns
        """
        meta_memories = []
        
        for pattern in patterns:
            # Create a searchable meta-memory from each pattern
            meta_memory = {
                "content": f"{pattern['pattern_type'].title()}: {pattern['description']}",
                "pattern_type": pattern["pattern_type"],
                "confidence": pattern.get("confidence", 0.5)
            }
            meta_memories.append(meta_memory)
        
        return meta_memories


# Singleton instance
dream_consolidator = DreamConsolidator()
