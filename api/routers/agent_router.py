import globals
import json
from fastapi import APIRouter, HTTPException
from agents.core.agent import InMemoryRunner
from api.schemas.agent_schema import QueryRequest, QueryResponse

# Initialize the APIRouter
agent_router = APIRouter(
    prefix="/core-agent",
    tags=["Core Agent Query"]
)

@agent_router.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    """
    Receives a user prompt and passes it to the ADK Agent for processing.
    Endpoint: /core-agent/query
    """
    if not globals.global_runner:
        raise HTTPException(
            status_code=503, detail="Agent service is not initialized."
        )

    try:
        # The global_runner type hint ensures correct methods are used
        runner: InMemoryRunner = globals.global_runner 
        response_text = await runner.run_debug(request.prompt)
        
        return QueryResponse(response=response_text)
    
    except Exception as e:
        print(f"Agent Execution Error: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error processing prompt with agent: {e}"
        )