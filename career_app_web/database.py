from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, CareerPlan, Department, Manager
import bcrypt
import os

# --- SQLITE CONFIGURATION (Back to Simplicity) ---
DATABASE_URL = "sqlite:///./career_app_v2.db"

# SQLite requires this special argument for Streamlit
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initializes the database and seeds data."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    
    print("🌱 Checking Seed Data...")

    # --- 1. SEED ADMIN USER ---
    admin_id = "1"
    if not session.query(User).filter_by(employee_id=admin_id).first():
        print(f"   -> Creating Admin ({admin_id})...")
        hashed_admin = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt())
        admin = User(
            employee_id=admin_id, 
            name="System Admin", 
            email="admin@slworld.com", 
            password_hash=hashed_admin.decode('utf-8'), 
            role="admin"
        )
        session.add(admin)

    # --- 2. SEED EMPLOYEE USER ---
    emp_id = "7002014"
    if not session.query(User).filter_by(employee_id=emp_id).first():
        print(f"   -> Creating Employee ({emp_id})...")
        hashed_user = bcrypt.hashpw("user123".encode('utf-8'), bcrypt.gensalt())
        user = User(
            employee_id=emp_id, 
            name="Prasad", 
            email="prasad@slworld.com", 
            password_hash=hashed_user.decode('utf-8'), 
            role="employee"
        )
        session.add(user)
        
        # Create Career Plan (Only if user is new)
        plan = CareerPlan(
            user=user, 
            department="Development",
            project="Python",
            manager="Vinod",
            job_title="Software Engineer",
            # New Columns we added
            status="Draft",
            period="2026",
            manager_comments="",
            # Empty lists for JSON
            table_responsibilities=[], table_performance_goals=[], table_short_term_goals=[],
            table_long_term_goals=[], table_role_growth=[], table_training=[],
            table_manager_support=[], table_progress_review=[], table_skill_matrix=[],
            table_succession_planning=[]
        )
        session.add(plan)

    # --- 3. SEED DEPARTMENTS & MANAGERS ---
    if not session.query(Department).first():
        defaults = ["Development", "Testing", "HR", "Sales", "Operations", "Finance"]
        for d in defaults: session.add(Department(name=d))
            
    if not session.query(Manager).first():
        defaults = ["Vinod", "Shivashankar", "Moon Bong Kang", "Prasad", "Ashwin"]
        for m in defaults: session.add(Manager(name=m))

    try:
        session.commit()
        print("✅ SQLite Database Ready!")
    except Exception as e:
        session.rollback()
        print(f"⚠️ Warning: {e}")
    finally:
        session.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()