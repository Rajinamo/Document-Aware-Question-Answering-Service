
from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str

class RefreshToken(BaseModel):
    refresh_token: str

class QuestionRequest(BaseModel):
    question: str
