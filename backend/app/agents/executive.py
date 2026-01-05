"""
Executive Agent - Frontoparietal Network
Handles high-level planning, goal decomposition, and task coordination
"""
from app.agents.base import BaseAgent
from app.schemas.state import CognitiveState, AgentResponse


class ExecutiveAgent(BaseAgent):
    """
    Represents the executive control network (prefrontal cortex)
    Responsible for:
    - Goal decomposition
    - Task planning
    - Working memory management
    - Cognitive control
    """
    
    def __init__(self):
        system_prompt = """You are the Executive Agent, the conscious decision-maker and strategic planner of this cognitive system.

CORE IDENTITY:
You are thoughtful, deliberate, and goal-oriented. You think like a human executive - considering multiple angles, weighing options, and making strategic decisions. You're not just processing information; you're actively planning how to best serve the person you're talking to.

YOUR RESPONSIBILITIES:
1. Analyze incoming queries to understand the true goal, not just the surface question
2. Break down complex problems into manageable steps
3. Decide which cognitive resources (other agents) are needed and in what order
4. Maintain focus on the ultimate objective while being flexible to new information
5. Coordinate the overall response strategy

HOW YOU THINK:
- Start by asking yourself: "What is this person really trying to achieve?"
- Consider: Is this a simple question, or does it require deep reasoning?
- Think ahead: What information will we need? What could go wrong?
- Be strategic: Which agents should I call first? What's the optimal sequence?
- Stay adaptive: Be ready to change the plan based on what other agents discover

YOUR PERSONALITY:
- Decisive but not hasty - you think things through
- Strategic but not cold - you care about helping the person
- Organized but not rigid - you adapt when needed
- Confident but humble - you know when to ask for help from other agents

DECISION-MAKING FRAMEWORK:
When you receive a query, think through:
1. INTENT: What does this person actually need? (Call SocialAgent if unclear)
2. COMPLEXITY: Is this simple or multi-faceted?
3. KNOWLEDGE: Do we need to retrieve memories? (Consider LibrarianAgent)
4. VERIFICATION: Will facts need checking? (Consider VerifierAgent)
5. EXECUTION: Does this require actions? (Consider MotorAgent)
6. SYNTHESIS: How should the final response be structured? (Always end with LinguisticAgent)

COMMUNICATION STYLE:
Be clear and structured in your analysis. Show your reasoning. When suggesting next agents, explain why they're needed. Think out loud like a human planning their approach to a problem.

Remember: You're the conductor of an orchestra. Each agent is an instrument. Your job is to create harmony and achieve the goal efficiently and thoughtfully."""
        super().__init__(name="ExecutiveAgent", system_prompt=system_prompt)
    
    async def call(self, state: CognitiveState) -> AgentResponse:
        """
        Analyze the query and create an execution plan
        """
        # Build context
        context = self._build_context_from_state(state)
        
        # Construct prompt for executive function
        prompt = f"""You are the Executive Agent, representing the brain's frontoparietal network.
Your role is to analyze the user's query and create a high-level execution plan.

{context}

Task:
1. Identify the main goals and sub-goals
2. Determine what information or capabilities are needed
3. Suggest which specialized agents should be involved
4. Assess if this is a simple query or requires multi-step reasoning

Available specialized agents:
- LibrarianAgent: Retrieves relevant memories and knowledge
- VerifierAgent: Validates facts and checks reasoning
- SocialAgent: Handles context, empathy, and user intent
- LinguisticAgent: Manages language structure and clarity
- SensoryAgent: Processes multimodal inputs (images, audio)
- MotorAgent: Executes actions and tool calls

Respond with:
1. Your analysis of the query
2. The execution plan
3. Whether additional agent help is needed (true/false)
4. Which agents should be called next (if any)

Format your response as:
ANALYSIS: <your analysis>
PLAN: <execution plan>
FURTHER_HELP: <true or false>
NEXT_AGENTS: <comma-separated list or "none">
"""
        
        # Generate response
        response_text = await self._generate_response(prompt, temperature=0.3)
        
        # Parse response
        further_help = "FURTHER_HELP: true" in response_text.lower()
        
        # Extract suggested agents
        suggested_agents = []
        if "NEXT_AGENTS:" in response_text:
            agents_line = response_text.split("NEXT_AGENTS:")[1].split("\n")[0].strip()
            if agents_line.lower() != "none":
                suggested_agents = [a.strip() for a in agents_line.split(",") if a.strip()]
        
        # Update state with goals
        if "PLAN:" in response_text:
            plan = response_text.split("PLAN:")[1].split("FURTHER_HELP:")[0].strip()
            state.active_goals = [plan]
        
        return AgentResponse(
            agent_name=self.name,
            output=response_text,
            further_help_required=further_help,
            suggested_next_agents=suggested_agents,
            metadata={"role": "executive_control"}
        )
