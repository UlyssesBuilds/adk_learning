# app/models.py
from sqlalchemy import Column, String, DateTime, JSON, LargeBinary, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from .database import Base

class Job(Base):
    __tablename__ = "jobs"

    # We use a public-facing UUID and an internal integer primary key
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    status = Column(String, index=True, default="pending")
    result = Column(JSON, nullable=True)
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship to the image
    image = relationship("ImageStore", back_populates="job", uselist=False, cascade="all, delete-orphan")


class ImageStore(Base):
    __tablename__ = "image_store"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, unique=True)
    filename = Column(String, nullable=False)
    content_type = Column(String, nullable=False)
    data = Column(LargeBinary, nullable=False)
    
    # Relationship back to the job
    job = relationship("Job", back_populates="image")