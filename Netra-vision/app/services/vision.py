from dotenv import load_dotenv
import base64
from google import genai
import json

load_dotenv()


client = genai.Client()

CROP_ANALYSIS_PROMPT = """
    You are an expert agricultural scientist specializing in crop disease detection.
Analyze this image of a crop/plant and provide a detailed disease assessment.

Provide your analysis as a JSON object with exactly this structure:

{
"crop_detected": "Name of the crop or plant visible in the image",
"severity": "healthy" or "mild" or "moderate" or "severe" or "critical",
"diseases": [
        {
            "name": "Disease name",
            "confidence": 0.0 to 1.0,
            "description": "Brief description of the disease and visible symptoms"
        }
    ],
"treatments": [
        {
            "treatment_name": "Name of treatment",
            "treatment_type": "organic" or "chemical" or "preventive",
            "instructions": "Step by step treatment instructions",
            "urgency": "immediate" or "within_week" or "seasonal"
        }
    ],
    "overall_health": "One sentence summary of plant health",
    "additional_notes": "Any other observations or recommendations"
}
"""

async def analyse_image(image_content: bytes, content_type: str):
    """
    Analyse the image content using Google GenAI for disease detection.
    """

    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=[
        {"type": "text", "text": CROP_ANALYSIS_PROMPT},
        {
            "type": "image",
            "data": base64.b64encode(image_content).decode('utf-8'),
            "mime_type": content_type
        }
    ]
    )

    raw_text = interaction.output_text or ""

    # Clean Markdown codeblocks
    raw_text = raw_text.strip()
    if raw_text.startswith("```json"):
        raw_text = raw_text[7:]
    if raw_text.startswith("```"):
        raw_text = raw_text[3:]
    if raw_text.endswith("```"):
        raw_text = raw_text[:-3]
    raw_text = raw_text.strip()

    # Now parse clean JSON safely
    result_data = json.loads(raw_text)

    return result_data


    


