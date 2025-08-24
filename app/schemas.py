# app/schemas.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any

# Response model for the initial /food POST request
class JobCreatedResponse(BaseModel):
    job_id: str

# Base model for Job data
class JobBase(BaseModel):
    job_id: str
    status: str
    created_at: datetime
    
# Full response model for the /result/{job_id} GET request
class JobResultResponse(BaseModel):
    job_id: str
    status: str
    created_at: datetime
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    class Config:
        orm_mode = True # Allows Pydantic to read data from ORM models