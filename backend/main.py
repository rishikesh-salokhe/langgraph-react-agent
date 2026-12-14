import os
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from agent import run_agent  # loads .env, so keep above limits
from limits import guard

app = FastAPI(title="LangGraph ReAct Agent API")

# Websites allowed to call this API from a browser (comma-separated).
# Set ALLOWED_ORIGINS to your frontend's address when you deploy.
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip().rstrip("/") for o in ALLOWED_ORIGINS],
    allow_methods=["*"],
    allow_headers=["*"],
)

class AgentRequest(BaseModel):
    message: str = Field(max_length=4000)
    thread_id: str = Field(max_length=100)

class AgentResponse(BaseModel):
    response: str
    tool_calls: list[dict]

@app.get("/")
def health():
    return {"status": "ok", "agent": "LangGraph ReAct (gpt-4o-mini)"}

@app.post("/agent", response_model=AgentResponse, dependencies=[Depends(guard)])
def agent_endpoint(req: AgentRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="message cannot be empty")
    return run_agent(req.message, req.thread_id)