# image_agent.py
import tensorflow as tf
from PIL import Image
import numpy as np
from langchain.tools import tool
import os
from utils import MODEL_PATH

class ImageAgent:
    def __init__(self):
        # Load the trained model
        self.model = tf.keras.models.load_model(MODEL_PATH)
        
        # Define class names (update with your actual class names)
        self.CLASS_NAMES = ['Potato__Early_blight', 'Potato__healthy', 'Potato__late_blight']  
        
        # Treatment recommendations for each class
        self.TREATMENTS = {
            'Potato__healthy': {
                'status': "No disease detected",
                'cause': "Leaf is healthy and shows no signs of infection.",
                'symptoms': "Normal green color, no spots, no lesions, no yellowing.",
                'management': [
                    "No treatment needed.",
                    "Continue current watering and fertilization practices.",
                    "Monitor plants regularly to catch early signs of disease.",
                    "Maintain good spacing for airflow to prevent fungal growth."
                ]
            },
            'Potato__Early_blight': {
                'status': "Fungal disease detected",
                'cause': "Caused by the fungus Alternaria solani.",
                'symptoms': "Dark brown to black spots with concentric rings (target-like pattern), usually starting on older leaves.",
                'management': [
                    "Apply protective fungicides (e.g., chlorothalonil, mancozeb, or copper-based).",
                    "Remove and destroy infected leaves to stop disease spread.",
                    "Rotate crops – avoid planting potatoes/tomatoes in the same soil consecutively.",
                    "Maintain balanced fertilization to keep plants strong.",
                    "Avoid overhead watering to reduce leaf wetness."
                ]
            },
            'Potato__late_blight': {
                'status': "Severe fungal-like disease detected",
                'cause': "Caused by Phytophthora infestans (oomycete).",
                'symptoms': "Irregular dark brown/black water-soaked lesions, often with a pale green/yellow halo. Rapid leaf wilting and collapse under humid conditions.",
                'management': [
                    "Apply systemic fungicides (e.g., metalaxyl, copper-based sprays, or phosphonates).",
                    "Immediately remove and destroy heavily infected plants.",
                    "Ensure good air circulation and reduce humidity around plants.",
                    "Avoid overhead irrigation; water at the base of plants.",
                    "Rotate crops and use certified disease-free seeds/tubers."
                ]
            }
        }
    
    def process_image(self, image_path: str) -> str:
        """
        Analyze uploaded image for pest and disease detection.
        
        Args:
            image_path: Path to the uploaded image file
            
        Returns:
            Analysis results with confidence scores and treatment recommendations
        """
        try:
            # Check if file exists
            if not os.path.exists(image_path):
                return f"Error: File not found at path {image_path}"
            
            # Load and preprocess image
            img = Image.open(image_path).convert('RGB')
            img = img.resize((224, 224))  # Adjust based on your model's expected input
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            
            # Make prediction
            predictions = self.model.predict(img_array)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = np.max(predictions[0])
            
            # Get class name
            if predicted_class_idx < len(self.CLASS_NAMES):
                class_name = self.CLASS_NAMES[predicted_class_idx]
                treatment_info = self.TREATMENTS.get(class_name, {})
            else:
                class_name = "unknown"
                treatment_info = {}
            
            # Format detailed response
            response = f"🌱 Plant Health Analysis Results\n\n"
            response += f"🔍 Detection: {class_name}\n"
            response += f"📊 Confidence: {confidence:.2%}\n\n"
            
            if treatment_info:
                response += f"📋 Status: {treatment_info.get('status', 'Unknown')}\n"
                response += f"🔬 Cause: {treatment_info.get('cause', 'Unknown')}\n"
                response += f"⚠️ Symptoms: {treatment_info.get('symptoms', 'Unknown')}\n\n"
                
                response += "💡 Management Recommendations:\n"
                for i, recommendation in enumerate(treatment_info.get('management', []), 1):
                    response += f"{i}. {recommendation}\n"
            else:
                response += "Unable to identify. Please consult with an agricultural expert.\n"
            
            # Get top 3 predictions
            top_indices = np.argsort(predictions[0])[-3:][::-1]
            if len(top_indices) > 1:
                response += "\n🔍 Other possible identifications:\n"
                for i, idx in enumerate(top_indices[1:], 1):  # Skip the first (top) prediction
                    if idx < len(self.CLASS_NAMES):
                        response += f"{i}. {self.CLASS_NAMES[idx]} ({predictions[0][idx]:.2%} confidence)\n"
            
            return response
        
        except Exception as e:
            return f"Error processing image: {str(e)}"

# Create a global instance
image_agent = ImageAgent()

# Tool function for LangChain compatibility
@tool
def analyze_pest_disease(image_path: str) -> str:
    """
    Analyze uploaded image for pest and disease detection.
    
    Args:
        image_path: Path to the uploaded image file
        
    Returns:
        Analysis results with confidence scores and treatment recommendations
    """
    return image_agent.process_image(image_path)