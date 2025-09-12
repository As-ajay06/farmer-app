# soil_agent.py
from langchain.tools import tool
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from utils import GROQ_API_KEY

class SoilAgent:
    def __init__(self):
        self.llm = ChatGroq(groq_api_key=GROQ_API_KEY, model_name="llama-3.1-8b-instant")
    
    def get_soil_advice(self, query: str, location: str = None, crop_type: str = None, soil_data: dict = None) -> str:
        """
        Provide soil health recommendations and fertilizer guidance based on location and crop type.
        
        Args:
            query: The user's query about soil
            location: Geographic location (e.g., "Punjab, India")
            crop_type: Type of crop (e.g., "wheat", "rice")
            soil_data: Optional soil parameters (pH, N-P-K levels, etc.)
            
        Returns:
            Soil health recommendations and fertilizer guidance
        """
        # Extract information from query if not provided directly
        if not location and "punjab" in query.lower():
            location = "Punjab, India"
        
        if not crop_type:
            if "wheat" in query.lower():
                crop_type = "wheat"
            elif "rice" in query.lower():
                crop_type = "rice"
            elif "corn" in query.lower() or "maize" in query.lower():
                crop_type = "corn"
        
        prompt_template = """You are an agricultural expert specializing in soil health and fertilizers.
        Provide detailed recommendations for {crop_type} cultivation in {location}.
        {soil_data_text}
        
        Query: {query}
        
        Include:
        1. Ideal soil conditions for this crop
        2. Fertilizer recommendations (types, quantities, schedule)
        3. Soil amendment suggestions if needed
        4. Any location-specific considerations
        5. Organic alternatives if available
        
        Format your response in clear sections with bullet points."""
        
        prompt = ChatPromptTemplate.from_template(prompt_template)
        
        soil_data_text = ""
        if soil_data:
            soil_data_text = f"Additional soil data: {str(soil_data)}"
        
        if not crop_type:
            crop_type = "common crops in the region"
        
        if not location:
            location = "your region"
        
        chain = prompt | self.llm
        response = chain.invoke({
            "location": location,
            "crop_type": crop_type,
            "soil_data_text": soil_data_text,
            "query": query
        })
        
        return response.content

# Create a global instance
soil_agent = SoilAgent()

# Tool function for LangChain compatibility
@tool
def get_soil_recommendations(location: str, crop_type: str = None, soil_data: dict = None) -> str:
    """
    Provide soil health recommendations and fertilizer guidance based on location and crop type.
    
    Args:
        location: Geographic location (e.g., "Punjab, India")
        crop_type: Type of crop (e.g., "wheat", "rice")
        soil_data: Optional soil parameters (pH, N-P-K levels, etc.)
        
    Returns:
        Soil health recommendations and fertilizer guidance
    """
    # For the tool function, we need to create a query from the parameters
    query_parts = []
    if location:
        query_parts.append(f"location: {location}")
    if crop_type:
        query_parts.append(f"crop: {crop_type}")
    if soil_data:
        query_parts.append(f"soil data: {soil_data}")
    
    query = "Soil advice for " + ", ".join(query_parts)
    
    return soil_agent.get_soil_advice(
        query=query,
        location=location,
        crop_type=crop_type,
        soil_data=soil_data
    )