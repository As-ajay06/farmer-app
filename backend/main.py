# --- ⚙️ Section 1: Imports and Setup ---
import os
import uuid
import asyncio
import tempfile
import time
from contextlib import asynccontextmanager
from typing import TypedDict, List, Optional, Any, Dict

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from weather_agent import get_weather_alerts
from soil_agent import get_personalized_soil_recommendations
from market_agent import get_market_prices
from location_agent import detect_user_location, set_manual_location

from utils import GROQ_API_KEY, DEFAULT_LOCATION
from image_agent import analyze_plant_health 

# --- 🧠 Section 2: Session Management ---
class SessionManager:
    """Manages in-memory user sessions and conversation history."""
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def get_session(self, session_id: str) -> Dict[str, Any]:
        """Retrieves or creates a user session."""
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "chat_history": [],
                "user_location": DEFAULT_LOCATION,
                "created_at": time.time()
            }
        return self.sessions[session_id]

    def update_session(self, session_id: str, updates: Dict[str, Any]):
        """Updates an existing session with new data, typically the chat history."""
        if session_id in self.sessions:
            self.sessions[session_id].update(updates)

    def cleanup_old_sessions(self, max_age: int = 3600):
        """Removes inactive sessions to manage memory."""
        current_time = time.time()
        to_delete = [
            sid for sid, data in self.sessions.items()
            if current_time - data.get("created_at", 0) > max_age
        ]
        for sid in to_delete:
            del self.sessions[sid]
        if to_delete:
            print(f"Cleaned up {len(to_delete)} old sessions.")

session_manager = SessionManager()

# --- 🚀 Section 3: Application Lifespan ---
async def cleanup_task():
    """Background task to periodically clean up old sessions."""
    while True:
        await asyncio.sleep(3600)
        session_manager.cleanup_old_sessions()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handles startup and shutdown events for the FastAPI application."""
    print("🚀 AgriSmart Advisory System is starting up...")
    task = asyncio.create_task(cleanup_task())
    yield
    print("🛑 System shutting down.")
    task.cancel()

# ---  FastAPI App Initialization ---
app = FastAPI(
    title="AgriSmart Advisory System",
    description="An AI-powered agricultural advisor using a tool-calling agent.",
    version="4.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 🤖 Section 4: The Master Agent ---
class QueryRequest(BaseModel):
    text: Optional[str] = None
    session_id: Optional[str] = None

class QueryResponse(BaseModel):
    response: str
    session_id: str

tools = [
    get_weather_alerts, get_personalized_soil_recommendations, get_market_prices,
    detect_user_location, set_manual_location,
    analyze_plant_health
]

prompt = ChatPromptTemplate.from_messages([
    ("system", """You are AgriSmart, a helpful and friendly AI assistant for farmers in India.
- Your current location is set to: {user_location}.
- You have access to specialized tools for weather, soil, market prices, and location.
- Analyze the user's question carefully to determine which tool, if any, is needed.
- If a user asks a multi-part question, you must use multiple tools to provide a complete answer.
- If the question is a general greeting or something you can answer without a tool, do so naturally.
- Always be polite and provide actionable advice. Format complex information with bullet points."""),
    ("placeholder", "{chat_history}"),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

llm = ChatGroq(groq_api_key=GROQ_API_KEY, model_name="openai/gpt-oss-120b")
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# --- ⛓️ Section 5: The LangGraph Workflow ---
class AgentState(TypedDict):
    input: str
    user_location: str
    chat_history: List[BaseMessage]
    session_id: str
    image_path: Optional[str]

# ### REFINED: Graph nodes are now stateless and non-blocking ###
async def call_agent_node(state: AgentState) -> Dict[str, Any]:
    """Invokes the main agent for text-based queries and returns the full response."""
    print("--- CALLING MASTER AGENT ---")
    result = await agent_executor.ainvoke({
        "input": state["input"],
        "chat_history": state["chat_history"],
        "user_location": state["user_location"]
    })
    response_text = result.get("output", "I encountered an error. Please try again.")
    
    updated_history = state["chat_history"] + [
        HumanMessage(content=state["input"]),
        AIMessage(content=response_text)
    ]
    return {"chat_history": updated_history, "input": response_text}

async def image_analysis_node(state: AgentState) -> Dict[str, Any]:
    """Handles image analysis in a non-blocking way."""
    print("--- PERFORMING IMAGE ANALYSIS ---")
    if state.get("image_path"):
        # Run the blocking I/O function in a separate thread to avoid freezing the server
        response = await asyncio.to_thread(analyze_plant_health, state["image_path"])
        updated_history = state["chat_history"] + [
            HumanMessage(content="[Image Analysis Query]"),
            AIMessage(content=response)
        ]
        return {"chat_history": updated_history, "input": response}
    # This case should ideally not be hit due to the router, but it's a safe fallback.
    return {"input": "No image was provided for analysis."}

def route_query(state: AgentState) -> str:
    """Routes the query to the appropriate node based on image presence."""
    return "image_analysis" if state.get("image_path") else "call_agent"

# --- Build and Compile the Graph ---
workflow = StateGraph(AgentState)
workflow.add_node("image_analysis", image_analysis_node)
workflow.add_node("call_agent", call_agent_node)
workflow.set_conditional_entry_point(route_query, {"image_analysis": "image_analysis", "call_agent": "call_agent"})
workflow.add_edge("image_analysis", END)
workflow.add_edge("call_agent", END)
app_workflow = workflow.compile()

# --- 🌐 Section 6: FastAPI Endpoints ---
@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Processes a text-based query using the LangGraph workflow."""
    session_id = request.session_id or str(uuid.uuid4())
    session = session_manager.get_session(session_id)
    
    initial_state = AgentState(
        input=request.text or "",
        user_location=session.get("user_location", DEFAULT_LOCATION),
        chat_history=session.get("chat_history", []),
        session_id=session_id,
        image_path=None
    )
    
    try:
        result = await app_workflow.ainvoke(initial_state)
        # ### FIXED: Persist the updated state AFTER the graph has run ###
        session_manager.update_session(session_id, {"chat_history": result["chat_history"]})
        return QueryResponse(response=result["input"], session_id=session_id)
    except Exception as e:
        print(f"Error during query processing: {e}")
        raise HTTPException(status_code=500, detail="An error occurred while processing your request.")

@app.post("/upload-image", response_model=QueryResponse)
async def upload_image(file: UploadFile = File(...), session_id: str = Form(None)):
    """Processes an image upload using the LangGraph workflow."""
    session_id = session_id or str(uuid.uuid4())
    session = session_manager.get_session(session_id)
    
    temp_path = ""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        initial_state = AgentState(
            input="Analyze this plant leaf image.",
            user_location=session.get("user_location", DEFAULT_LOCATION),
            chat_history=session.get("chat_history", []),
            session_id=session_id,
            image_path=temp_path
        )
        
        result = await app_workflow.ainvoke(initial_state)
        # ### FIXED: Persist the updated state AFTER the graph has run ###
        session_manager.update_session(session_id, {"chat_history": result["chat_history"]})
        return QueryResponse(response=result["input"], session_id=session_id)
    except Exception as e:
        print(f"Error during image processing: {e}")
        raise HTTPException(status_code=500, detail="An error occurred while processing the image.")
    finally:
        # Ensure temporary file is always cleaned up
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)

# --- Main Execution Block ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("front:app", host="0.0.0.0", port=8000)