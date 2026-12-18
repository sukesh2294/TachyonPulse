from sqlalchemy import Column, String, Integer
from sqlalchemy.dialects.postgresql import JSONB
from backend.database import Base

class Profile(Base):
    __tablename__ = "profiles"

    session_id = Column(String, primary_key=True)
    total_samples = Column(Integer, nullable=False)
    profile_data = Column(JSONB, nullable=False)