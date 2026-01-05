"""
Memory Loader Service
Processes and stores facts into long-term memory (Pinecone)
Uses Gemini for processing and OpenAI for embeddings
"""
import os
import uuid
from typing import List, Dict, Any
from datetime import datetime
import google.generativeai as genai
from dotenv import load_dotenv

from app.services.memory import memory_service

load_dotenv()


class MemoryLoader:
    """
    Processes raw facts through Gemini and stores them in vector database
    """
    
    def __init__(self):
        # Configure Gemini for fact processing
        google_key = os.getenv("GOOGLE_API_KEY")
        if google_key and google_key != "your_google_api_key_here":
            genai.configure(api_key=google_key)
            self.model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-3-flash"))
            print("✓ Memory Loader initialized with Gemini")
        else:
            self.model = None
            print("WARNING: Gemini not configured. Memory Loader will not work.")
    
    async def process_and_store_facts(
        self,
        facts: List[Dict[str, Any]],
        category: str = "general"
    ) -> Dict[str, Any]:
        """
        Process facts through Gemini and store in vector database
        
        Args:
            facts: List of fact objects, each with at least a 'content' field
            category: Category/tag for organizing memories
        
        Returns:
            Dictionary with processing results
        """
        if not self.model:
            return {
                "success": False,
                "error": "Gemini not configured",
                "stored_count": 0
            }
        
        results = {
            "success": True,
            "processed_facts": [],
            "stored_count": 0,
            "errors": []
        }
        
        for fact in facts:
            try:
                # Extract fact content
                fact_content = fact.get("content", "")
                if not fact_content:
                    results["errors"].append({"fact": fact, "error": "No content field"})
                    continue
                
                # Process fact through Gemini
                processed = await self._process_fact_with_gemini(fact_content, fact)
                
                # Store each processed fact
                for processed_fact in processed:
                    memory_id = str(uuid.uuid4())
                    
                    # Prepare metadata
                    metadata = {
                        "category": category,
                        "original_content": fact_content,
                        "processed_at": datetime.utcnow().isoformat(),
                        "source": "memory_loader",
                    }
                    
                    # Store in vector database
                    success = await memory_service.store_memory(
                        memory_id=memory_id,
                        text=processed_fact,
                        metadata=metadata
                    )
                    
                    if success:
                        results["stored_count"] += 1
                        results["processed_facts"].append({
                            "id": memory_id,
                            "original": fact_content,
                            "processed": processed_fact,
                            "metadata": metadata
                        })
                    else:
                        results["errors"].append({
                            "fact": fact_content,
                            "error": "Failed to store in vector database"
                        })
            
            except Exception as e:
                results["errors"].append({
                    "fact": fact,
                    "error": str(e)
                })
        
        # Update success status
        results["success"] = results["stored_count"] > 0
        
        return results
    
    async def _process_fact_with_gemini(
        self,
        fact_content: str,
        original_fact: Dict[str, Any]
    ) -> List[str]:
        """
        Process a single fact through Gemini
        Gemini may split it into multiple facts or enrich it
        
        Returns:
            List of processed fact strings
        """
        # Build processing prompt
        prompt = f"""You are a knowledge processing system. Your task is to process the following fact for storage in long-term memory.

Original Fact:
{fact_content}

Additional Context:
{original_fact}

Instructions:
1. Analyze the fact and determine if it contains multiple distinct pieces of information
2. If it contains multiple facts, split them into separate statements
3. Enrich each fact with relevant context to make it more searchable and understandable
4. Ensure each fact is self-contained and clear
5. Maintain factual accuracy - do not add information that isn't implied

Output Format:
Return a JSON array of processed facts. Each fact should be a complete, self-contained statement.

Example:
Input: "Paris is the capital of France and has a population of 2.2 million"
Output: [
  "Paris is the capital of France",
  "Paris has a population of approximately 2.2 million people"
]

Now process the fact above and return ONLY the JSON array:"""

        try:
            # Generate response from Gemini
            response = await self.model.generate_content_async(
                prompt,
                generation_config={"temperature": 0.3}
            )
            
            # Parse response
            response_text = response.text.strip()
            
            # Try to extract JSON array
            import json
            
            # Remove markdown code blocks if present
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            # Parse JSON
            processed_facts = json.loads(response_text)
            
            # Ensure it's a list
            if isinstance(processed_facts, str):
                processed_facts = [processed_facts]
            elif not isinstance(processed_facts, list):
                processed_facts = [fact_content]
            
            return processed_facts
        
        except Exception as e:
            print(f"Error processing fact with Gemini: {e}")
            # Fallback: return original fact
            return [fact_content]


# Singleton instance
memory_loader = MemoryLoader()
