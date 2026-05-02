from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import Generator

# SQLite database URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./digital_card.db"

# Create engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create session local
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class
Base = declarative_base()

# Student Model
class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    roll_number = Column(String(50), unique=True, nullable=False, index=True)  # Increased length
    class_name = Column(String(50), nullable=False)
    contact_number = Column(String(15), nullable=False)
    school_name = Column(String(200), nullable=False)
    home_address = Column(String(500), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    
    # Parent/Guardian Info
    parent_name = Column(String(100), nullable=True)
    parent_contact = Column(String(15), nullable=True)
    blood_group = Column(String(5), nullable=True)
    
    # Social Media
    facebook_id = Column(String(100), nullable=True)
    instagram_id = Column(String(100), nullable=True)
    github_account = Column(String(100), nullable=True)
    
    # Location Tracking
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location_landmark = Column(String(200), nullable=True)
    last_location_update = Column(DateTime, nullable=True)
    
    # Course Interests
    selected_courses = Column(JSON, default=[])
    course_priorities = Column(JSON, default={})
    course_interest_submitted = Column(Boolean, default=False)
    
    # Self Review
    programming_skill = Column(Integer, nullable=True)  # 1-5
    technical_strengths = Column(Text, nullable=True)
    improvement_areas = Column(Text, nullable=True)
    favorite_language = Column(String(50), nullable=True)
    career_goal = Column(String(200), nullable=True)
    self_review_completed = Column(Boolean, default=False)
    
    # Teacher Reviews
    teacher_reviews = Column(JSON, default=[])
    teacher_review_completed = Column(Boolean, default=False)
    
    # Additional Info
    suggestions = Column(Text, nullable=True)
    achievements = Column(Text, nullable=True)
    
    # Metadata
    qr_code_path = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "roll_number": self.roll_number,
            "class_name": self.class_name,
            "contact_number": self.contact_number,
            "school_name": self.school_name,
            "home_address": self.home_address,
            "email": self.email,
            "parent_name": self.parent_name,
            "parent_contact": self.parent_contact,
            "blood_group": self.blood_group,
            "facebook_id": self.facebook_id,
            "instagram_id": self.instagram_id,
            "github_account": self.github_account,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "location_landmark": self.location_landmark,
            "selected_courses": self.selected_courses,
            "programming_skill": self.programming_skill,
            "favorite_language": self.favorite_language,
            "career_goal": self.career_goal,
            "teacher_reviews": self.teacher_reviews,
            "achievements": self.achievements,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

# Create tables
Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()