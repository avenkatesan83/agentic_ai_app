from agents.core.agent import InMemoryRunner
from typing import Optional
from google.cloud import spanner


# Initialize the global runner variable to None. 
# It will be set later in main.py's startup event.
global_runner: InMemoryRunner = None

# --- Spanner DB Configuration ---
PROJECT_ID = "cb0484532a-learnccai-gc"
INSTANCE_ID = "adk-poc-agent-db"
DATABASE_ID = "adk-agent-poc-db"
TABLE_NAME = "users" 
# -----------------------------

# Global variables for Spanner connection
spanner_client: Optional[spanner.Client] = None
database: Optional[spanner.Database] = None