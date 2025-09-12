import streamlit as st
import requests

# --- Configuration ---
# Make sure your FastAPI backend is running at this address.
API_BASE_URL = "http://localhost:8000"

# --- Page Setup ---
st.set_page_config(page_title="AgriSmart Assistant", page_icon="🌱", layout="centered")

# --- Session State Initialization ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I'm your AgriSmart Assistant. Ask me about crop prices, weather, or upload a photo of a plant leaf."}
    ]
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# ## NEW: Add this to track the file upload and prevent loops
if "processed_file_id" not in st.session_state:
    st.session_state.processed_file_id = None

# --- Helper Function to Handle API Responses ---
def handle_api_response(response):
    """Processes the API response and updates session state."""
    if response.status_code == 200:
        data = response.json()
        if data.get("session_id") and st.session_state.session_id is None:
            st.session_state.session_id = data["session_id"]
            print(f"New session started: {st.session_state.session_id}")
        return data["response"]
    else:
        try:
            error_details = response.json().get("detail", response.text)
        except Exception:
            error_details = response.text
        st.error(f"API Error: {response.status_code} - {error_details}")
        return "Sorry, I encountered an error. Please try again."

# --- Sidebar for Image Upload ---
with st.sidebar:
    st.header("🌱 AgriSmart Assistant")
    st.info("Upload an image of a plant leaf to check for diseases.")
    uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

# --- Main Chat Interface ---
st.title("Chat with your Farming Advisor")
st.write("Get instant advice on weather, market prices, soil health, and more.")

# Display existing chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Handle File Upload Logic (outside the sidebar declaration) ---
# ## CHANGED: This logic is now outside the sidebar and uses session_state to avoid loops.
if uploaded_file is not None and uploaded_file.file_id != st.session_state.processed_file_id:
    # Mark the file as processed
    st.session_state.processed_file_id = uploaded_file.file_id

    # Display the user's action in the chat
    with st.chat_message("user"):
        st.image(uploaded_file, caption="You uploaded this image.", width=250)

    st.session_state.messages.append({"role": "user", "content": f"[Image Uploaded: {uploaded_file.name}]"})

    # Make the API call
    with st.chat_message("assistant"):
        with st.spinner("Analyzing the image..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            payload = {"session_id": st.session_state.session_id} if st.session_state.session_id else {}
            
            try:
                response = requests.post(f"{API_BASE_URL}/upload-image", files=files, data=payload)
                assistant_response = handle_api_response(response)
                st.markdown(assistant_response)
                st.session_state.messages.append({"role": "assistant", "content": assistant_response})
            except requests.exceptions.ConnectionError:
                error_msg = f"Connection Error: Could not connect to the API at {API_BASE_URL}. Is the backend running?"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": "Sorry, I can't reach my brain right now. Please make sure the server is running."})

# --- Handle Text Input ---
if prompt := st.chat_input("What would you like to know?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            payload = {"text": prompt, "session_id": st.session_state.session_id}
            try:
                response = requests.post(f"{API_BASE_URL}/query", json=payload)
                assistant_response = handle_api_response(response)
                st.markdown(assistant_response)
            except requests.exceptions.ConnectionError:
                error_msg = f"Connection Error: Could not connect to the API at {API_BASE_URL}. Is the backend running?"
                st.error(error_msg)
                assistant_response = "Sorry, I can't reach my brain right now. Please make sure the server is running."
            
            st.session_state.messages.append({"role": "assistant", "content": assistant_response})