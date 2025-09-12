import os
from dotenv import load_dotenv

load_dotenv()

def get_env_variable(var_name, default=None):
    return os.getenv(var_name, default)

# API Keys
GROQ_API_KEY = get_env_variable("GROQ_API_KEY")
TAVILY_API_KEY = get_env_variable("TAVILY_API_KEY")
OPENWEATHER_API_KEY = get_env_variable("OPENWEATHER_API_KEY")

# Model paths
MODEL_PATH = "final_model.keras"

# Default values
DEFAULT_LOCATION = "India"  # Fallback location