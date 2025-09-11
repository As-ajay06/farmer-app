# app.py (Corrected and Improved)
import os
import streamlit as st
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq
from langchain.memory import ConversationBufferMemory
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain.tools import tool
from PIL import Image
import tempfile

# --- Import Your Specialist Tools ---
# Ensure these files are updated with the @tool decorator and Pydantic args_schema
from location_agent import get_location_info
from weather_agent import get_weather_alerts
from soil_agent import get_soil_recommendations
from market_agent import get_market_prices
from image_agent import analyze_pest_disease

# --- 1. Set Token Limit & Initialize LLM ---
# The model can be changed here. max_tokens controls the length of the response.
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_tokens=2048)

# --- 2. Define Tools with Structured Inputs ---
# Using Pydantic models (args_schema) makes the tools much more reliable.

class SoilMarketInput(BaseModel):
    crop_type: str = Field(description="The agricultural crop, e.g., 'wheat', 'rice'.")
    location: str = Field(description="The city and state, e.g., 'Indore, Madhya Pradesh'.")

@tool
def weather_tool(location: str) -> str:
    """Provides weather alerts and farming advice for a specific location."""
    return get_weather_alerts(location)

@tool(args_schema=SoilMarketInput)
def soil_tool(crop_type: str, location: str) -> str:
    """Gives soil health recommendations for a specific crop and location."""
    return get_soil_recommendations({"crop_type": crop_type, "location": location})

@tool(args_schema=SoilMarketInput)
def market_tool(crop_type: str, location: str) -> str:
    """Provides current market prices and trends for a crop in a location."""
    return get_market_prices({"crop_type": crop_type, "location": location})

@tool
def pest_tool(image_path: str) -> str:
    """Analyzes a plant image from a file path to detect pests or diseases."""
    return analyze_pest_disease(image_path)

# --- 3. Create a Truly Conversational Agent ---

# This function creates the agent and memory ONCE and stores it.
@st.cache_resource
def create_conversational_agent():
    """Initializes the conversational agent and its memory."""
    tools = [weather_tool, soil_tool, market_tool, pest_tool]
    
    # A more robust prompt that explicitly uses variables
    system_prompt = """
    You are Kisan Mitra, a helpful AI assistant for farmers in India.
    Your current location is set to: {current_location}.
    - Always use this location for any tools that require a location, unless the user specifies a different one in their prompt.
    - Be conversational and helpful.
    - If you need a crop type for the soil or market tools and don't know it, you MUST ask the user.
    - To analyze a plant for disease, you need an image. If an image has been uploaded, use the `pest_tool`. If not, ask the user to upload one.
    """
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])

    # The memory object that will be used throughout the session
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    
    agent = create_tool_calling_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        memory=memory  # Connect the memory directly to the executor
    )
    return agent_executor

# --- 4. Build the Streamlit Chatbot Interface ---

def main():
    st.set_page_config(page_title="Kisan Mitra", page_icon="🌾", layout="centered")
    st.title("🌾 Kisan Mitra - Your Farming Friend")

    # Initialize session state variables
    if "agent_executor" not in st.session_state:
        st.session_state.agent_executor = create_conversational_agent()
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": "Hello! How can I help you today?"}]
    if "current_location" not in st.session_state:
        st.session_state.current_location = "Indore, Madhya Pradesh" # Default location
    if "image_path" not in st.session_state:
        st.session_state.image_path = None

    # Sidebar for location and image upload
    with st.sidebar:
        st.header("🌍 Location")
        if st.button("Detect My Location"):
            with st.spinner("Detecting..."):
                loc_info = get_location_info()
                st.session_state.current_location = f"{loc_info.get('city')}, {loc_info.get('state')}"
                st.success(f"Location set to: {st.session_state.current_location}")
        
        st.info(f"📍 Current Location: **{st.session_state.current_location}**")

        st.header("📸 Plant Health Check")
        uploaded_file = st.file_uploader("Upload an image of a plant leaf", type=["jpg", "jpeg", "png"])

        if uploaded_file is not None:
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                st.session_state.image_path = tmp_file.name # Save the path
            
            st.image(uploaded_file, caption="Image ready for analysis.")
            st.info("Image uploaded. You can now ask me to analyze it in the chat.")

    # Display chat messages from history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle user input
    if prompt := st.chat_input("Ask me about farming..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # The agent now gets the location and image path as context
                    response = st.session_state.agent_executor.invoke({
                        "input": prompt,
                        "current_location": st.session_state.current_location,
                        # Pass image path only if the user's prompt is about the image
                        "image_path": st.session_state.image_path if "analyze" in prompt.lower() or "image" in prompt.lower() else None
                    })
                    st.markdown(response["output"])
                    st.session_state.messages.append({"role": "assistant", "content": response["output"]})
                    
                    # After analysis, clear the image path to avoid reusing it
                    if st.session_state.image_path:
                        os.unlink(st.session_state.image_path)
                        st.session_state.image_path = None

                except Exception as e:
                    error_msg = f"Sorry, an error occurred: {e}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

if __name__ == "__main__":
    main()