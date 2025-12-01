import globals
from dotenv import load_dotenv
from fastapi import FastAPI
from agents.core.agent import initialize_runner, MissingAPIKeyError
from api.routers import agent_router
from contextlib import asynccontextmanager

# --- Configuration and Initialization ---

load_dotenv()
print("✅ Environment variables loaded.")

# --- FastAPI Lifecycle Hook using Lifespan ---

# NOTE: We define the lifespan function first, then create the app instance once.

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initializes the Agent Runner and Spanner Client when the FastAPI application starts."""
    
    # 1. Initialize Agent Runner
    print("\n🚀 Initializing ADK Agent Runner...")

    try:
        # Agent Initialization
        globals.global_runner = initialize_runner()
        print("✅ Runner is ready.")
    
    except MissingAPIKeyError as e:
        # Handles missing API key for the Agent Runner
        print(f"❌ Initialization Error: {e}")
        raise RuntimeError("Agent setup failed due to missing API key credentials.") from e
    except Exception as e:
        # Catch-all for other initialization errors
        print(f"❌ Unknown Initialization Error: {e}")
        raise RuntimeError("Agent setup failed due to an unexpected error.") from e

    # Yield control back to FastAPI to start serving requests
    yield
    
    # Cleanup phase (runs on shutdown)
    print("Application shutdown complete.")


# --- Redefine the FastAPI application instance to use the lifespan context manager ---
app = FastAPI(
    title="ADK Agent API", 
    description="Exposes the Gemini ADK Helpful Assistant via a REST endpoint.",
    lifespan=lifespan # Attach the lifecycle hook here
)

# --- Include all routers in the main application ---
app.include_router(agent_router)