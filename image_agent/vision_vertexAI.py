# vision_service.py
import vertexai
from vertexai.generative_models import GenerativeModel, Part
import json

# It's good practice to initialize this once in your application's setup
# vertexai.init(project="your-gcp-project-id", location="your-gcp-region")

def get_nutritional_analysis_from_image(
    image_location: str,
    project_id: str,
    location: str
) -> dict:
    """
    Analyzes a food image using Vertex AI's Gemini Pro Vision model and
    returns a structured JSON object with nutritional information.

    Args:
        image_location (str): The GCS URI (e.g., "gs://bucket/image.png") or a public URL of the image.
        project_id (str): Your Google Cloud project ID.
        location (str): The GCP region for your project (e.g., "us-central1").

    Returns:
        A dictionary containing the parsed nutritional analysis.
    """
    # Initialize Vertex AI - you might do this once when your app starts
    vertexai.init(project=project_id, location=location)

    # Use a powerful vision model
    vision_model = GenerativeModel("gemini-1.5-pro-preview-0409") # Or another suitable vision model

    # This is the detailed prompt that will be sent to the Gemini model.
    # We moved the detailed instructions from your agent to here, as this
    # is the prompt for the vision model itself.
    prompt_text = """
    You are a world-renowned food nutritionist with expertise in visual food analysis.
    Carefully examine the provided image and return a JSON object with your analysis.

    Your analysis process:
    1. Identify all food items present.
    2. Estimate portion sizes and total weight in grams based on visual cues.
    3. Calculate comprehensive nutritional information for the ACTUAL foods you see.
    4. Assess your confidence level (0.0 to 1.0) based on image quality.

    CRITICAL RULES:
    - Never use placeholder or example data.
    - If you cannot clearly identify food items, say so in the analysis_notes.
    - Provide realistic nutritional estimates.
    - Include reasoning for your portion size estimates in analysis_notes.

    OUTPUT FORMAT - Return ONLY a valid JSON object matching this exact structure:
    {
      "name": "Detailed description of actual foods seen (e.g., 'Grilled salmon fillet with steamed broccoli and quinoa')",
      "grams": <estimated_total_weight_in_grams as an integer>,
      "confidence": <confidence_score_between_0_and_1 as a float>,
      "nutrition": {
        "calories": <total_calories_calculated as an integer>,
        "protein": <protein_grams_calculated as an integer>,
        "carbs": <carbs_grams_calculated as an integer>,
        "fat": <fat_grams_calculated as an integer>,
        "fiber": <fiber_grams_calculated as an integer>,
        "sugar": <sugar_grams_calculated as an integer>
      },
      "analysis_notes": "Brief explanation of what you saw and how you estimated portions."
    }
    """

    # Prepare the image part of the prompt
    image_part = Part.from_uri(image_location, mime_type="image/png") # Adjust mime_type if needed

    try:
        # Generate the content
        response = vision_model.generate_content([image_part, prompt_text])

        # Extract, clean, and parse the JSON response
        json_string = response.text.strip().replace("```json", "").replace("```", "")
        analysis_result = json.loads(json_string)
        return analysis_result

    except Exception as e:
        print(f"Error calling Vertex AI: {e}")
        return {"error": str(e)}