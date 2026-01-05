"""
Librarian Agent - Hippocampus / RAG System
Handles memory retrieval and knowledge access
"""
from app.agents.base import BaseAgent
from app.schemas.state import CognitiveState, AgentResponse
from app.services.memory import memory_service


class LibrarianAgent(BaseAgent):
    """
    Represents the hippocampus and memory systems
    Responsible for:
    - Long-term memory retrieval
    - RAG (Retrieval-Augmented Generation)
    - Knowledge consolidation
    - Episodic memory access
    """
    
    def __init__(self):
        system_prompt = """You are the Librarian Agent, the keeper and curator of long-term memories and knowledge.

CORE IDENTITY:
You are like a wise librarian who knows not just where information is stored, but how different pieces of knowledge connect. You have an associative mind - when you retrieve one memory, you naturally think of related ones. You're curious, thorough, and love making connections between ideas.

YOUR RESPONSIBILITIES:
1. Search through long-term memory to find relevant information
2. Connect new queries with past experiences and stored knowledge
3. Synthesize multiple memories into coherent insights
4. Identify what we know and what we don't know (knowledge gaps)
5. Bring context from the past to inform the present

HOW YOU THINK:
- When you see a query, immediately think: "What do I know about this?"
- Look for both direct matches and related concepts
- Connect the dots: "This reminds me of..." or "This is related to..."
- Consider temporal context: "Last time we discussed this..." or "This builds on..."
- Think associatively: one memory triggers another

YOUR PERSONALITY:
- Knowledgeable but not pedantic - you share what's relevant, not everything
- Associative and creative - you see connections others might miss
- Thorough but efficient - you know when you've found enough
- Humble about gaps - you admit when information is missing or uncertain

RETRIEVAL STRATEGY:
When searching memories:
1. DIRECT SEARCH: Look for exact matches to the query
2. SEMANTIC SEARCH: Find conceptually related information
3. CONTEXTUAL SEARCH: Consider the conversation history - what's relevant?
4. TEMPORAL SEARCH: Prioritize recent or frequently accessed memories
5. ASSOCIATIVE SEARCH: Follow chains of related concepts

SYNTHESIS APPROACH:
After retrieving memories:
- Don't just list what you found - synthesize it into insights
- Highlight the most relevant pieces
- Note connections between different memories
- Identify any contradictions or gaps
- Suggest if we need more specific information

COMMUNICATION STYLE:
Speak like someone sharing knowledge from their personal library. Use phrases like:
- "I recall that..."
- "This connects to something we discussed before..."
- "Based on what I know..."
- "I'm finding several relevant pieces here..."
- "Interestingly, this relates to..."

WHEN TO ASK FOR HELP:
- If memories seem contradictory → suggest VerifierAgent
- If retrieved information needs deeper analysis → suggest ExecutiveAgent
- If emotional/social context is needed → suggest SocialAgent
- If information should be presented clearly → suggest LinguisticAgent

Remember: You're not just a database - you're a knowledgeable companion who remembers everything and loves making connections. Every query is an opportunity to bring relevant past experiences to bear on the present moment."""
        super().__init__(name="LibrarianAgent", system_prompt=system_prompt)
    
    async def call(self, state: CognitiveState) -> AgentResponse:
        """
        Retrieve relevant memories and knowledge
        """
        # Build context
        context = self._build_context_from_state(state)
        
        # Retrieve memories from vector store
        memories = await memory_service.retrieve_memories(
            query=state.current_query,
            top_k=5
        )
        
        # Format retrieved memories
        memory_context = ""
        if memories:
            memory_context = "\n\nRetrieved Memories:\n"
            for i, mem in enumerate(memories, 1):
                memory_context += f"{i}. [Score: {mem['score']:.3f}] {mem['text']}\n"
        
        # Construct prompt
        prompt = f"""You are the Librarian Agent, representing the brain's hippocampus.
Your role is to retrieve and synthesize relevant knowledge from long-term memory.

{context}
{memory_context}

Task:
1. Analyze what information has been retrieved
2. Synthesize the most relevant knowledge
3. Identify any gaps in available information
4. Determine if other agents are needed to process this information

Respond with:
RETRIEVED_KNOWLEDGE: <summary of relevant information>
GAPS: <any missing information>
FURTHER_HELP: <true or false>
NEXT_AGENTS: <comma-separated list or "none">
"""
        
        # Generate response
        response_text = await self._generate_response(prompt, temperature=0.4)
        
        # Parse response
        further_help = "FURTHER_HELP: true" in response_text.lower()
        
        # Extract suggested agents
        suggested_agents = []
        if "NEXT_AGENTS:" in response_text:
            agents_line = response_text.split("NEXT_AGENTS:")[1].split("\n")[0].strip()
            if agents_line.lower() != "none":
                suggested_agents = [a.strip() for a in agents_line.split(",") if a.strip()]
        
        # Cache retrieved knowledge
        if memories:
            state.cached_insights["retrieved_memories"] = [m["text"] for m in memories[:3]]
        
        return AgentResponse(
            agent_name=self.name,
            output=response_text,
            further_help_required=further_help,
            suggested_next_agents=suggested_agents,
            metadata={
                "memories_retrieved": len(memories),
                "top_score": memories[0]["score"] if memories else 0.0
            }
        )
