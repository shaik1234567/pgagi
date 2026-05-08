from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import datetime

Base = declarative_base()

class InterviewSession(Base):
    __tablename__ = 'interview_sessions'
    id = Column(String, primary_key=True)
    candidate_name = Column(String)
    role = Column(String)
    resume_skills = Column(Text)
    experience_level = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    interactions = relationship("Interaction", back_populates="session")

class Interaction(Base):
    __tablename__ = 'interactions'
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey('interview_sessions.id'))
    question = Column(Text)
    answer = Column(Text)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    
    session = relationship("InterviewSession", back_populates="interactions")

engine = create_engine('sqlite:///data/interview.db')
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
