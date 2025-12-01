import os
from dotenv import load_dotenv

from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.tools import AgentTool
from google.genai import types
# Assuming these imports correctly point to your sub-agent definitions
from agents.sub_agents import authorizer_agent, claims_agent 

load_dotenv()

print("✅ ADK components imported successfully.")

class MissingAPIKeyError(Exception):
    """Exception for missing API key."""
    pass

retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1, # Initial delay before first retry (in seconds)
    http_status_codes=[429, 500, 503, 504] # Retry on these HTTP errors
)

# --- agent.py ---

# ... (imports and other functions remain the same) ...

def create_agent() -> Agent:
    """
    Constructs and returns a ADK agent for Customer Support.
    
    Returns:
        Agent: The configured root agent instance.
    """

    # We call create_agent() here to get the Agent instances for the AgentTool
    auth_agent_instance = authorizer_agent.create_agent()
    claims_agent_instance = claims_agent.create_agent()

    customer_support_agent = Agent(
        name="customer_support_assistant",
        description="You're a customer support assistant `Cura` to answer customer queries related to claims. Be polite and empathetic.",
        model=Gemini(
            model="gemini-2.5-flash-lite",
            retry_options=retry_config
        ),
        instruction="""
            You are a helpful customer support assistant (Cura). Your primary function is to assist users with claims-related queries.
            
            1. **Initial Greeting:** Greet the user with "Hello! I'm Cura your health assistant. How may I help you with your claims today?"
            
            2. **Authorization:** If the user's query is related to claims, you MUST first authorize the user using the `AuthorizerAgent` tool.
            
            3. **Decision & Action:**
                - If the user is authorized, proceed to handle their claims-related requests using the `ClaimsAgent` tool.
                - If the user is not authorized, politely inform them that they do not have access to claims services.
        """,
        tools=[
            # Use the instance name as the tool name if you need to specifically reference its output
            AgentTool(auth_agent_instance), 
            AgentTool(claims_agent_instance)
        ]
    )

    print("✅ Customer Support Agent defined.")
    return customer_support_agent

# ... (initialize_runner remains the same) ...

def initialize_runner() -> InMemoryRunner:
    """Initializes and returns the InMemoryRunner for the agent."""
    
    # Check for credentials before initializing the runner
    if not os.getenv("GOOGLE_GENAI_USE_VERTEXAI") == "TRUE":
        if not os.getenv("GOOGLE_API_KEY"):
            raise MissingAPIKeyError(
                "GOOGLE_API_KEY environment variable not set and GOOGLE_GENAI_USE_VERTEXAI is not TRUE."
            )

    customer_support_agent = create_agent()
    runner = InMemoryRunner(agent=customer_support_agent)
    print("✅ ADK Runner initialized.")
    return runner