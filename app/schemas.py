from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class OtpRequest(BaseModel):
    purpose: str


class OtpVerify(BaseModel):
    code: str
    purpose: str


class ElectionCreate(BaseModel):
    title: str
    description: Optional[str] = None
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None


class ElectionOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    starts_at: Optional[datetime]
    ends_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class CandidateCreate(BaseModel):
    name: str
    bio: Optional[str] = None


class CandidateOut(BaseModel):
    id: int
    election_id: int
    name: str
    bio: Optional[str]

    class Config:
        from_attributes = True


class VoteCreate(BaseModel):
    election_id: int
    candidate_id: int
    otp_code: str


class VoteOut(BaseModel):
    id: int
    user_id: int
    election_id: int
    candidate_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ResumeInput(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = []
    experiences: List[str] = []
    education: List[str] = []


class ResumeOut(BaseModel):
    content_markdown: str