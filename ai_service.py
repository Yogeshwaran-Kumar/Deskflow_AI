
import os

from google import genai
from pydantic import BaseModel, Field
from dotenv import load_dotenv


# ---------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# ---------------------------------------

load_dotenv()


# ---------------------------------------
# 2. INITIALIZE GEMINI CLIENT
# ---------------------------------------

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing in .env")

client = genai.Client(api_key=api_key)


# ---------------------------------------
# 3. DEFINE AI OUTPUT STRUCTURE
# ---------------------------------------

class AIAnalysis(BaseModel):

    category: str = Field(
        description="Technical category of the complaint"
    )

    suggested_priority: str = Field(
        description="Recommended priority: low, medium, high or urgent"
    )

    recommendation: str = Field(
        description="Recommended troubleshooting steps for IT support"
    )

    confidence: float = Field(
        ge=0,
        le=1,
        description="Model-reported confidence score between 0 and 1"
    )


# ---------------------------------------
# 4. GEMINI AI CLASSIFICATION
# ---------------------------------------

def analyze_ticket(title: str, description: str):

    prompt = f"""
    You are an experienced IT Helpdesk Support Analyst.

    Analyze the employee complaint below.

    TICKET TITLE:
    {title}

    TICKET DESCRIPTION:
    {description}

    Perform the following tasks:

    1. Identify the technical category.
    2. Recommend a priority level.
    3. Suggest practical troubleshooting steps.
    4. Estimate your confidence in the classification.

    Allowed categories:
    Hardware, Software, Network, Access, Security, Other.

    Allowed priority levels:
    low, medium, high, urgent.

    Priority guidelines:
    - Low: Minor inconvenience.
    - Medium: Normal technical issue.
    - High: Major disruption affecting work.
    - Urgent: Critical outage or serious security incident.

    Do not invent technical facts.
    Do not claim that a problem has been resolved.
    Base your analysis only on the supplied complaint.
    """

    # Request structured JSON output from Gemini
    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": AIAnalysis.model_json_schema()
        },
        store=False
    )

    # Convert Gemini response into a validated Pydantic object
    result = AIAnalysis.model_validate_json(
        response.output_text
    )

    # Validate allowed categories and priority levels
    allowed_categories = {
        "Hardware", "Software", "Network",
        "Access", "Security", "Other"
    }

    allowed_priorities = {
        "low", "medium", "high", "urgent"
    }

    if result.category not in allowed_categories:
        raise ValueError("Gemini returned an invalid category")

    if result.suggested_priority not in allowed_priorities:
        raise ValueError("Gemini returned an invalid priority")

    return result
