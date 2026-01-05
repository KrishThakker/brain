"""
Memory Service - The Librarian (Hippocampus)
Handles long-term memory storage and retrieval using Pinecone
"""
import os
from typing import List, Dict, Any, Optional
from pinecone import Pinecone
import google.generativeai as genai
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()


class MemoryService:
    """
    Vector database integration for long-term memory
    Implements RAG (Retrieval-Augmented Generation) capabilities
    """
    
    def __init__(self):
        # Initialize Pinecone client
        self.api_key = os.getenv("PINECONE_API_KEY")
        self.environment = os.getenv("PINECONE_ENVIRONMENT")
        self.index_name = os.getenv("PINECONE_INDEX_NAME", "cognitive-memory")
        
        # Initialize OpenAI client for embeddings
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key and openai_key != "your_openai_api_key_here":
            self.openai_client = AsyncOpenAI(api_key=openai_key)
            print("✓ OpenAI embeddings initialized")
        else:
            self.openai_client = None
            print("WARNING: OpenAI not configured. Embeddings will not work.")
        
        if self.api_key and self.api_key != "your_pinecone_api_key_here":
            try:
                self.pc = Pinecone(api_key=self.api_key)
                self._ensure_index_exists()
                print("✓ Pinecone memory service initialized")
            except Exception as e:
                self.pc = None
                print(f"WARNING: Pinecone initialization failed: {e}")
                print("Memory service running in mock mode.")
        else:
            self.pc = None
            print("WARNING: Pinecone not configured. Memory service running in mock mode.")
    
    def _ensure_index_exists(self):
        """Create index if it doesn't exist"""
        if not self.pc:
            return
            
        existing_indexes = [index.name for index in self.pc.list_indexes()]
        
        if self.index_name not in existing_indexes:
            # Create index with 1536 dimensions (OpenAI text-embedding-3-small)
            # Pinecone v5.x uses simplified spec
            self.pc.create_index(
                name=self.index_name,
                dimension=1536,
                metric="cosine",
                spec={
                    "serverless": {
                        "cloud": "aws",
                        "region": self.environment or "us-east-1"
                    }
                }
            )
        
        self.index = self.pc.Index(self.index_name)
    
    async def store_memory(
        self,
        memory_id: str,
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Store a memory with its vector embedding
        """
        if not self.pc:
            return False
        
        try:
            # Generate embedding using Gemini
            embedding = await self._generate_embedding(text)
            
            # Upsert to Pinecone
            self.index.upsert(
                vectors=[{
                    "id": memory_id,
                    "values": embedding,
                    "metadata": {
                        "text": text,
                        **(metadata or {})
                    }
                }]
            )
            return True
        except Exception as e:
            print(f"Error storing memory: {e}")
            return False
    
    async def retrieve_memories(
        self,
        query: str,
        top_k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant memories using semantic search
        """
        if not self.pc:
            return []
        
        try:
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)
            
            # Query Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True,
                filter=filter_dict
            )
            
            # Extract and return matches
            memories = []
            for match in results.matches:
                memories.append({
                    "id": match.id,
                    "score": match.score,
                    "text": match.metadata.get("text", ""),
                    "metadata": match.metadata
                })
            
            return memories
        except Exception as e:
            print(f"Error retrieving memories: {e}")
            return []
    
    async def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector using OpenAI text-embedding-3-small
        """
        if not self.openai_client:
            raise Exception("OpenAI client not initialized. Please set OPENAI_API_KEY.")
        
        try:
            response = await self.openai_client.embeddings.create(
                model="text-embedding-3-small",
                input=text,
                encoding_format="float"
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            raise
    
    async def delete_memory(self, memory_id: str) -> bool:
        """Delete a specific memory"""
        if not self.pc:
            return False
        
        try:
            self.index.delete(ids=[memory_id])
            return True
        except Exception as e:
            print(f"Error deleting memory: {e}")
            return False


# Singleton instance
memory_service = MemoryService()
