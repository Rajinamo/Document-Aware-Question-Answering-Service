
from sqlalchemy import Column, Integer, String, Text
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True)
    hashed_password = Column(String(255))

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    content = Column(Text, nullable=False)      # 🔹 ONE CHUNK ONLY
    embedding = Column(Text, nullable=False)    # 🔹 embedding of that chunk
    page_no = Column(Integer, nullable=True) 

