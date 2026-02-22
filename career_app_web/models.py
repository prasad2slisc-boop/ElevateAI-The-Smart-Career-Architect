from sqlalchemy import Column, Integer, String, JSON, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func # <--- NEW IMPORT for Timestamps

Base = declarative_base()

# --- CONFIGURATION TABLES ---
class Department(Base):
    __tablename__ = 'departments'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

class Manager(Base):
    __tablename__ = 'managers'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

class ProjectConfig(Base):
    __tablename__ = 'project_configs'
    id = Column(Integer, primary_key=True)
    project_name = Column(String, unique=True, nullable=False)
    team_lead = Column(String, nullable=False)

# --- USER TABLE ---
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    employee_id = Column(String, unique=True, nullable=False)
    name = Column(String)
    email = Column(String, unique=True)
    password_hash = Column(String) 
    role = Column(String) # 'admin' or 'employee'
    
    career_plan = relationship("CareerPlan", back_populates="user", uselist=False)

# --- CAREER PLAN TABLE (FINAL VERSION) ---
class CareerPlan(Base):
    __tablename__ = 'career_plans'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    
    # 1. Profile Info
    job_title = Column(String)
    department = Column(String)
    manager = Column(String)
    project = Column(String)
    reviewer = Column(String)
    team_lead = Column(String)
    
    # 2. Status & Tracking (NEW ENTERPRISE FIELDS)
    status = Column(String, default="Draft")  # Options: 'Draft', 'Submitted', 'Approved'
    period = Column(String, default="2026")   # For future-proofing (e.g., '2026', '2027')
    last_updated = Column(DateTime(timezone=True), onupdate=func.now()) # Auto-updates timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 3. Feedback (NEW)
    manager_comments = Column(String, default="") 
    
    # 4. Profile Image
    profile_image = Column(String) 
    
    # 5. Dates
    start_date = Column(String)
    due_date = Column(String)
    review_date = Column(String)
    next_review_date = Column(String)
    
    # 6. JSON Data Tables
    table_responsibilities = Column(JSON, default=list)
    table_performance_goals = Column(JSON, default=list)
    table_short_term_goals = Column(JSON, default=list)
    table_long_term_goals = Column(JSON, default=list)
    table_role_growth = Column(JSON, default=list)
    table_training = Column(JSON, default=list)
    table_manager_support = Column(JSON, default=list)
    table_progress_review = Column(JSON, default=list)
    table_skill_matrix = Column(JSON, default=list)
    table_succession_planning = Column(JSON, default=list)
    
    user = relationship("User", back_populates="career_plan")