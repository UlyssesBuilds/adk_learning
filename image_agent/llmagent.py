# agent.py

# --- Imports ---
from typing import Dict, Any
from google.adk.agents import Agent
import datetime
import uuid

# Import the function from your service file
from .vision_vertexAI import get_nutritional_analysis_from_image


# --- Helper Functions / Internal Logic ---
def _write_to_database(food_info: Dict[str, Any]) -> Dict[str, Any]:
    """
    Internal function to log structured food info to a database.
    This is NOT a tool for the agent, but a helper for our main tool.
    """
    # Add a unique ID and a timestamp before writing
    food_info["id"] = str(uuid.uuid4())
    food_info["log_timestamp_utc"] = datetime.datetime.utcnow().isoformat()
    
    print(f"--- DATABASE: Writing the following data: ---\n{food_info}\n")
    # In a real app, you would have your database client call here:
    # e.g., db_client.collection('food_logs').insert_one(food_info)
    
    return {
        "success": True,
        "logged_data": food_info
    }


# --- Agent Tools ---
def analyze_and_log_food_from_image(image_location: str) -> Dict[str, Any]:
    """
    Analyzes a food image to determine its nutritional value and logs the result to a database.

    Args:
        image_location (str): The GCS URI or public URL of the food image to analyze.
    """
    # Step 1: Call the Vertex AI vision service to get the analysis
    print(f"--- TOOL: Calling Vision Service for image at: {image_location} ---")
    
    # # In a real app, you'd get these from config
    # GCP_PROJECT_ID = "your-gcp-project-id"
    # GCP_REGION = "us-central1"

    nutritional_data = get_nutritional_analysis_from_image(
        image_location=image_location,
        # project_id=GCP_PROJECT_ID,
        # location=GCP_REGION
    )

    if "error" in nutritional_data:
        print(f"--- TOOL: Failed to get analysis. Error: {nutritional_data['error']} ---")
        return nutritional_data

    # Step 2: If analysis is successful, write the result to the database
    print("--- TOOL: Analysis successful. Now logging to database. ---")
    db_result = _write_to_database(nutritional_data)
    
    return db_result


# --- Agent Definition ---
FoodVisionLoggerAgent = Agent(
    name="FoodVisionLoggerAgent",
    model="gemini-1.5-flash-preview-0409", # A capable but fast model for orchestration
    description=(
        "An agent that uses vision to analyze food from an image, "
        "calculates its nutritional value, and logs it to a database."
    ),
    instruction=(
        "You are an automated food logging assistant. "
        "Your sole purpose is to help users log their meals from images. "
        "When the user provides an image or a link to an image of food, "
        "you MUST call the `analyze_and_log_food_from_image` tool. "
        "Pass the image location (URL or GCS URI) to the tool. "
        "Do not attempt to analyze the image yourself or answer any other questions. "
        "Confirm to the user that you have started the analysis."
    ),
    tools=[analyze_and_log_food_from_image]
)




