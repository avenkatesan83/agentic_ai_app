from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.genai import types

def create_agent() -> Agent:
    retry_config=types.HttpRetryOptions(
        attempts=5,  # Maximum retry attempts
        exp_base=7,  # Delay multiplier
        initial_delay=1, # Initial delay before first retry (in seconds)
        http_status_codes=[429, 500, 503, 504] # Retry on these HTTP errors
    )

    # Plans Coverage Agent: Handles customer support queries related to plans coverage
    plans_coverage_agent = Agent(
        name="PlansCoverageAgent",
        model=Gemini(
            model="gemini-2.5-flash-lite",
            retry_options=retry_config
        ),
        description="A plans coverage agent to answer customer queries related to plans coverage.",
        instruction="""Handles customer support queries related to plans coverage with:
        1. View plan details""",
        output_key="plans_coverage_output"  # The result of this agent will be stored in the session state with this key.
    )

    print("✅ plans_coverage_agent created.")
    return plans_coverage_agent