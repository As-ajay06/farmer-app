# main.py

# --- ⚙️ Section 1: Imports and Setup ---
# Basic Python libraries for file operations, unique IDs, and asynchronous tasks.
import os
import uuid
import asyncio
import tempfile

# Helper for managing startup and shutdown events in the FastAPI app.
from contextlib import asynccontextmanager

# LangGraph components for building the AI's decision-making logic (the "workflow").
from langgraph.graph import StateGraph, END 

# Typing hints for making the code clearer and preventing bugs.
from typing import TypedDict, List, Optional, Any, Dict

# FastAPI framework for building the web server and API endpoints.
from fastapi import FastAPI, UploadFile, File, Form
# Pydantic for defining the structure of data in API requests/responses (data validation).
from pydantic import BaseModel

# LangChain components for building the agent.
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage # Represents different roles in a chat.
from langchain.agents import AgentExecutor, create_tool_calling_agent # The core engine that runs the agent.
from langchain_core.prompts import ChatPromptTemplate # For creating the instruction template for the AI.
from langchain_groq import ChatGroq # The specific LLM we are using (from Groq).

# --- Agent Tools ---
# Import the actual Python functions that the AI agent can decide to call.
# Each function is a "tool" that gives the AI a specific capability.
from weather_agent import get_weather_alerts
from soil_agent import get_soil_recommendations
from market_agent import get_market_prices
from location_agent import detect_user_location, set_manual_location
from image_agent import analyze_pest_disease

# --- Configuration ---
# Import sensitive keys and default settings from a separate 'utils.py' file.
from utils import GROQ_API_KEY, DEFAULT_LOCATION


# --- 🧠 Section 2: Session Management ---
# This class is responsible for remembering conversation history and other data for each user.

class SessionManager:
    """Manages user sessions and conversation history using a dictionary."""
    def __init__(self):
        # The main storage for all session data.
        # The key is the session_id (a unique string), and the value is another dictionary
        # containing chat history, location, etc. for that user.
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def get_session(self, session_id: str) -> Dict[str, Any]:
        """
        Retrieves a session by its ID. If the session doesn't exist, it creates a new one.
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "chat_history": [],
                "user_location": DEFAULT_LOCATION,
                "created_at": asyncio.get_event_loop().time() # Track creation time for cleanup.
            }
        return self.sessions[session_id]

    def update_session(self, session_id: str, updates: Dict[str, Any]):
        """
        Updates an existing session with new data.
        (Note: This function is defined but not currently used in the endpoints).
        """
        if session_id in self.sessions:
            self.sessions[session_id].update(updates)

    def cleanup_old_sessions(self, max_age: int = 3600): # Default: 1 hour
        """
        Removes old, inactive sessions to prevent memory from filling up over time.
        """
        current_time = asyncio.get_event_loop().time()
        # Find all session IDs that are older than the max_age.
        to_delete = [
            sid for sid, data in self.sessions.items()
            if current_time - data.get("created_at", 0) > max_age
        ]
        # Delete them from the sessions dictionary.
        for sid in to_delete:
            del self.sessions[sid]
        if to_delete:
            print(f"Cleaned up {len(to_delete)} old sessions.")

# Create a single instance of the SessionManager to be used by the whole application.
session_manager = SessionManager()

# --- Application Lifespan (Startup/Shutdown Events) ---

async def cleanup_task():
    """A background task that runs forever, cleaning up old sessions periodically."""
    while True:
        await asyncio.sleep(3600) # Wait for 1 hour.
        session_manager.cleanup_old_sessions()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages tasks that run when the server starts and stops.
    """
    print("🚀 AgriSmart Advisory System is starting up...")
    # When the server starts, create the background cleanup task.
    task = asyncio.create_task(cleanup_task())
    
    yield # The application runs while the 'yield' is active.
    
    # When the server stops, cancel the background task gracefully.
    print("🛑 System shutting down.")
    task.cancel()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="AgriSmart Advisory System",
    description="An AI-powered agricultural advisor using a tool-calling agent.",
    version="3.0.0",
    lifespan=lifespan # Connect the lifespan logic to the app.
)

# --- API Data Models (Request/Response Structures) ---
# These classes define the expected JSON format for API requests and responses.

class QueryRequest(BaseModel):
    """Defines the structure of a request to the /query endpoint."""
    text: Optional[str] = None
    session_id: Optional[str] = None

class QueryResponse(BaseModel):
    """Defines the structure of a response from all endpoints."""
    response: str
    session_id: str


# --- 🤖 Section 3: The Master Agent ---
# This is the core "brain" of the AI assistant.

# Consolidate all imported tool functions into a single list for the agent to use.
tools = [
    get_weather_alerts,
    get_soil_recommendations,
    get_market_prices,
    detect_user_location,
    set_manual_location,
    analyze_pest_disease,
]

# The Master Prompt: A template of instructions telling the AI how to behave.
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are AgriSmart, a helpful and friendly AI assistant for farmers in India.
- Your current location is set to: {user_location}.
- You have access to specialized tools for weather, soil, market prices, and location.
- **Analyze the user's question carefully to determine which tool, if any, is needed.**
- If a user asks a multi-part question (e.g., "What are wheat prices and is it going to rain?"), you must use multiple tools in sequence to provide a complete answer.
- If the question is a general greeting, conversation, or something you can answer without a tool, do so naturally.
- Always be polite and provide actionable advice. Format complex information with bullet points for clarity."""),
    # Placeholders that will be filled in with dynamic data during the conversation.
    ("placeholder", "{chat_history}"),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"), # Where the agent stores its internal thoughts/tool outputs.
])

# Initialize the Language Model (LLM) from Groq.
llm = ChatGroq(groq_api_key=GROQ_API_KEY, model_name="llama-3.1-8b-instant")

# Create the agent by binding the LLM, the tools, and the prompt together.
# The `create_tool_calling_agent` function creates an agent that is specialized
# in deciding which tools to call based on the user's input.
agent = create_tool_calling_agent(llm, tools, prompt)

# Create the Agent Executor. This is the runtime that actually executes the agent's decisions,
# calls the tools, gets their output, and passes it back to the agent until an answer is found.
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)


# --- ⛓️ Section 4: The LangGraph Workflow ---
# This section defines the application's logic flow as a state machine.

class AgentState(TypedDict):
    """Represents the state of our conversation graph. This data packet flows through the graph."""
    input: str
    user_location: str
    chat_history: List[BaseMessage]
    session_id: str
    image_path: Optional[str] # This field is crucial for routing between text and image tasks.

# --- Graph Nodes ---
# Each node is a function that performs a specific action.

async def call_agent_node(state: AgentState) -> AgentState:
    """This node handles all text-based queries by invoking the master agent."""
    print("--- CALLING MASTER AGENT ---")
    # Invoke the agent executor with the current state.
    result = await agent_executor.ainvoke({
        "input": state["input"],
        "chat_history": state["chat_history"],
        "user_location": state["user_location"]
    })
    response_text = result.get("output", "I encountered an error. Please try again.")
    
    # Update the chat history in the session.
    session = session_manager.get_session(state["session_id"])
    session["chat_history"].extend([HumanMessage(content=state["input"]), AIMessage(content=response_text)])
    
    # Update the state with the final response.
    state["input"] = response_text
    return state

def image_analysis_node(state: AgentState) -> AgentState:
    """This node handles the special case of image analysis, bypassing the main agent."""
    print("--- PERFORMING IMAGE ANALYSIS ---")
    if state.get("image_path"):
        # Directly call the image analysis tool.
        response = analyze_pest_disease(state["image_path"])
        
        # Update chat history in the session.
        session = session_manager.get_session(state["session_id"])
        session["chat_history"].extend([
            HumanMessage(content=f"[Image Analysis Query]"),
            AIMessage(content=response)
        ])
        
        # Update the state with the response.
        state["input"] = response
    return state

# --- Graph Router ---
# This function decides which node to execute first based on the current state.

def route_query(state: AgentState) -> str:
    """The router that decides which node to call based on the presence of an image path."""
    print(f"--- ROUTING QUERY: Image path is {'present' if state.get('image_path') else 'absent'} ---")
    if state.get("image_path"):
        return "image_analysis"
    else:
        return "call_agent"

# --- Build the Graph ---
# Here, we define the structure of our workflow.
workflow = StateGraph(AgentState)

# Add the nodes to the graph.
workflow.add_node("image_analysis", image_analysis_node)
workflow.add_node("call_agent", call_agent_node)

# Set the entry point of the graph. The `route_query` function will be called first.
workflow.set_conditional_entry_point(
    route_query,
    {
        "image_analysis": "image_analysis", # If router returns "image_analysis", go to that node.
        "call_agent": "call_agent",       # If router returns "call_agent", go to that node.
    }
)

# Define the edges. After either node finishes, the workflow should end.
workflow.add_edge("image_analysis", END)
workflow.add_edge("call_agent", END)

# Compile the workflow into a runnable application.
app_workflow = workflow.compile()


# --- 🌐 Section 5: FastAPI Endpoints ---
# These are the public URLs that the UI will interact with.

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Processes a farmer's text-based query."""
    # Use the provided session_id or create a new one for a new user.
    session_id = request.session_id or str(uuid.uuid4())
    session = session_manager.get_session(session_id)
    
    # Create the initial state to feed into the LangGraph workflow.
    initial_state = AgentState(
        input=request.text or "",
        user_location=session.get("user_location", DEFAULT_LOCATION),
        chat_history=session.get("chat_history", []),
        session_id=session_id,
        image_path=None # No image path for this text-only endpoint.
    )
    
    # Run the workflow. The router will direct this to the `call_agent_node`.
    result = await app_workflow.ainvoke(initial_state)
    
    # Return the final response from the workflow.
    return QueryResponse(response=result["input"], session_id=session_id)

@app.post("/upload-image", response_model=QueryResponse)
async def upload_image(file: UploadFile = File(...), session_id: str = Form(None)):
    """Uploads an image for direct analysis (e.g., for pest/disease detection)."""
    session_id = session_id or str(uuid.uuid4())
    session = session_manager.get_session(session_id)
    
    temp_path = ""
    try:
        # Save the uploaded file to a temporary location on the server.
        # This is necessary because our image tool needs a file path to read from.
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        # Create the initial state for the workflow.
        initial_state = AgentState(
            input="Analyze this plant leaf image.", # A default input text.
            user_location=session.get("user_location", DEFAULT_LOCATION),
            chat_history=session.get("chat_history", []),
            session_id=session_id,
            image_path=temp_path # Crucially, we provide the path to the saved image.
        )
        
        # Run the workflow. The router will see the `image_path` and direct this to `image_analysis_node`.
        result = await app_workflow.ainvoke(initial_state)
        
        return QueryResponse(response=result["input"], session_id=session_id)
    finally:
        # IMPORTANT: This `finally` block ensures the temporary file is always deleted,
        # even if an error occurs during processing. This prevents cluttering the server.
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)

# --- Main Execution Block ---
# This code runs only when you execute the script directly (e.g., `python main.py`).
if __name__ == "__main__":
    import uvicorn
    # Start the Uvicorn server, which hosts our FastAPI application.
    # host="0.0.0.0" makes the server accessible from other devices on the network.
    uvicorn.run(app, host="0.0.0.0", port=8000)