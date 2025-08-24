# image_agent/agent.py - MVP version for PostgreSQL + Local files
import os
from typing import Dict, Any
import datetime
import uuid
from .dependencies import get_db

# Configuration from environment variables
models.Base.metadata.create_all(bind=engine)

def analyze_and_log_food_from_image(image_path: str) -> Dict[str, Any]:
    """
    MVP function: Analyzes local image file with Vertex AI.
    
    Args:
        image_path (str): Local temp file path to the image
    """
    print(f"--- STARTING ANALYSIS: {image_path} ---")
    
    
    try:
        # Validate file exists
        if not os.path.exists(image_path):
            return {"success": False, "error": f"Image file not found: {image_path}"}
        

        try:
            import vertexai
            from vertexai.generative_models import GenerativeModel, Part
            import json
        except ImportError as e:
            return {"success": False, "error": f"Missing required libraries: {e}"}
        
        # Initialize Vertex AI
        print("Initializing Vertex AI...")
        vertexai.init()
        
        # Load the vision model
        vision_model = GenerativeModel("gemini-1.5-pro")
        
        # Read the image file
        print(f"Reading image file: {image_path}")
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
        
        print(f"Image size: {len(image_data)} bytes")
        
        # Determine MIME type based on file extension
        mime_type = "image/jpeg"  # default
        if image_path.lower().endswith('.png'):
            mime_type = "image/png"
        elif image_path.lower().endswith('.webp'):
            mime_type = "image/webp"
        elif image_path.lower().endswith('.heic'):
            mime_type = "image/heic"
            
        print(f"Using MIME type: {mime_type}")
        
        # Create image part
        image_part = Part.from_data(image_data, mime_type=mime_type)
        
        # Simple, clear prompt
        prompt = """
        Analyze this food image and return ONLY a JSON object with nutritional information.
        
        Identify the food items and estimate:
        - Total weight in grams
        - Calories and macronutrients
        - Your confidence level (0.0 to 1.0)
        
        Return ONLY valid JSON in this exact format:
        {
          "name": "Description of the food you see",
          "grams": 250,
          "confidence": 0.8,
          "nutrition": {
            "calories": 400,
            "protein": 25,
            "carbs": 30,
            "fat": 15,
            "fiber": 5,
            "sugar": 8
          },
          "analysis_notes": "What you observed and how you estimated portions"
        }
        """
        
        # Call Vertex AI
        print("Calling Vertex AI Gemini Vision...")
        response = vision_model.generate_content([image_part, prompt])
        
        if not response.text:
            return {"success": False, "error": "Empty response from Vertex AI"}
        
        print(f"Raw Vertex AI response: {response.text[:500]}...")
        
        # Clean and parse the JSON response
        json_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if json_text.startswith("```json"):
            json_text = json_text[7:]
        elif json_text.startswith("```"):
            json_text = json_text[3:]
        if json_text.endswith("```"):
            json_text = json_text[:-3]
        
        json_text = json_text.strip()
        
        # Parse JSON
        try:
            analysis_result = json.loads(json_text)
        except json.JSONDecodeError as e:
            print(f"JSON parsing failed. Raw text: {json_text}")
            return {"success": False, "error": f"Invalid JSON from AI: {str(e)}"}
        
        # Validate required fields
        required_fields = ["name", "grams", "confidence", "nutrition"]
        for field in required_fields:
            if field not in analysis_result:
                return {"success": False, "error": f"Missing field '{field}' in AI response"}
        
        # Add metadata for database storage
        analysis_result["id"] = str(uuid.uuid4())
        analysis_result["log_timestamp_utc"] = datetime.datetime.utcnow().isoformat()
        analysis_result["processed_with"] = "vertex-ai-gemini-1.5-pro"
        
        print("--- ANALYSIS SUCCESS ---")
        print(f"Detected: {analysis_result['name']}")
        print(f"Calories: {analysis_result['nutrition']['calories']}")
        print(f"Confidence: {analysis_result['confidence']}")
        
        return {
            "success": True,
            "logged_data": analysis_result
        }
        
    except Exception as e:
        print(f"--- ANALYSIS FAILED ---")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "success": False,
            "error": str(e)
        }
