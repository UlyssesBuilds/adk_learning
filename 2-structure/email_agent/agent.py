from google.adk.agents import LlmAgent
from pydantic import BaseModel, Field


#-- define output schema
class EmailContent(BaseModel):
    subject: str = Field(
        description="The subject of the email. Should be concise and relevant."
    )
    body: str = Field(
        description="The body content of the email. should be well formated with proper greeting, paragraph and signature."
    )


# --- email agent generator

root_agent = LlmAgent(
    name="email_agent",
    model="gemini-2.0-flash",
    instruction="""
    You are an Email Generation assistatnt. 
    Your task is to generate a well-structured email based on the provided context.
    
    GUIDELINES:
    - Read the provided context carefully.
    - Understand the purpose of the email and the intended recipient.
    - Use a professional tone and appropriate language.
    - write a well strucured email body
        *professional greeting
        *clear and concise main content
        *proper closing and signature
    - Email tone should match the purpose (formal for bussiness, friendly for colleagues).
    - Ensure the email is concise and to the point.

    IMPORTANT: your response should be a JSON object with the following keys:
    {
    "subject": The subject of the email.
    "body": The body content of the email.
    }

    DO not include any other text or formatting outside of this JSON structure.
    """,
    description="tool agent.",
    output_schema=EmailContent,  # enforce JSON output
    output_key="email",  # stores results in state/memory ['email']
    # memory=True,  # cannot use tools & use memory for multi-passing access

)