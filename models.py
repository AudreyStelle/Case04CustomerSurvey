# models.py
from typing import Optional
from pydantic import BaseModel, Field, EmailStr

class SurveySubmission(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=13, le=120)
    consent: bool = Field(..., description="Must be true to accept")
    rating: int = Field(..., ge=1, le=5)
    comments: Optional[str] = Field(None, max_length=1000)
    user_agent: Optional[str] = None        # <-- new optional field
    submission_id: Optional[str] = None    # <-- optional incoming submission_id

class StoredSurveyRecord(BaseModel):
    name: str
    email: str          # <-- hashed (SHA-256 hex string)
    age: str            # <-- hashed (SHA-256 hex string)
    consent: bool
    rating: int
    comments: Optional[str]
    user_agent: Optional[str]
    submission_id: str
    timestamp: str
 
