"""
Seed the database with project-to-lead mappings.
Run this once to initialize the system with the required mappings.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, ProjectConfig
import os

# Database setup (match your main.py setup)
DB_PATH = "career_app.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Default project mappings as per requirements
PROJECT_MAPPINGS = [
    ("IBS", "Rubesh"),
    ("SBW", "Pavitra"),
    ("PLBM", "Shivaprasad"),
    ("WPC", "Arun"),
    ("LDM", "Arun"),
    ("E2B", "Arun"),
    ("Platform", "Yogesh & Vinayak"),
]

# Check if projects already exist to avoid duplicates
existing_count = db.query(ProjectConfig).count()
if existing_count == 0:
    print("Seeding project mappings...")
    for project_name, team_lead in PROJECT_MAPPINGS:
        config = ProjectConfig(project_name=project_name, team_lead=team_lead)
        db.add(config)
    db.commit()
    print(f"✓ Successfully seeded {len(PROJECT_MAPPINGS)} project mappings.")
else:
    print(f"✓ Database already contains {existing_count} project mappings. Skipping seed.")

db.close()
