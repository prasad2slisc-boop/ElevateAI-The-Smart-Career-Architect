import streamlit as st
import bcrypt
import time
import re
from database import init_db, get_db
from models import User, Department, Manager, ProjectConfig
from views.employee import render_employee_dashboard
from views.admin import render_admin_dashboard
from css_utils import load_custom_css

# 1. Page Config
st.set_page_config(page_title="SL World Career", page_icon=None, layout="wide")
load_custom_css()
init_db()

# --- HELPER: SEED DATA ---
def seed_data():
    db = next(get_db())
    if not db.query(Department).first():
        defaults = ["Development", "Testing", "HR", "Sales", "Operations", "Finance"]
        for d in defaults: db.add(Department(name=d))
        db.commit()
    if not db.query(Manager).first():
        defaults = ["Vinod", "Shivashankar", "Moon Bong Kang", "Prasad", "Ashwini"]
        for m in defaults: db.add(Manager(name=m))
        db.commit()
    if not db.query(ProjectConfig).first():
        projects = [("IBS", "Rubesh"), ("SBW", "Pavitra"), ("PLBM", "Shivaprasad"), ("WPC", "Arun"), ("LDM", "Arun"), ("E2B", "Arun"), ("Platform", "Yogesh & Vinayak")]
        for project_name, team_lead in projects:
            db.add(ProjectConfig(project_name=project_name, team_lead=team_lead))
        db.commit()

seed_data()

# --- REDESIGNED AUTHENTICATION PAGE ---
def auth_page():
    col_brand, col_login = st.columns([1.2, 1])
    with col_brand:
        st.markdown("<br><br>", unsafe_allow_html=True)
        try:
            st.image("logo.png", width=630)
        except:
            st.markdown("<h1>SL WORLD <span style='color:#2563EB'>Portal</span></h1>", unsafe_allow_html=True)
        st.markdown("### Career Development Portal\nEmpowering employees to reach their full potential through structured career planning.")
    
    with col_login:
        st.markdown("<br><br>", unsafe_allow_html=True)
        db = next(get_db())
        tab_login, tab_register = st.tabs(["Sign In", "New Account"])
        
        with tab_login:
            email = st.text_input("Work Email", placeholder="name@company.com")
            password = st.text_input("Password", type="password")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Sign In", type="primary", use_container_width=True):
                user = db.query(User).filter_by(email=email).first()
                if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
                    st.session_state.update({'user_id': user.id, 'role': user.role, 'name': user.name})
                    st.rerun()
                else:
                    st.error("Invalid credentials.")

        with tab_register:
            new_name = st.text_input("Full Name", key="reg_name")
            new_email = st.text_input("Email", key="reg_email", placeholder="name@company.com")
            new_id = st.text_input("Employee ID", key="reg_id")
            show_pw = st.checkbox("Show password", key="reg_show_pw")
            pw_type = "default" if show_pw else "password"
            new_pass = st.text_input("Set Password", type=pw_type, key="reg_pass")
            confirm_pass = st.text_input("Confirm Password", type=pw_type, key="reg_pass_confirm")

            def password_score(pw: str) -> int:
                score = 0
                if len(pw) >= 8: score += 1
                if re.search(r"[A-Z]", pw): score += 1
                if re.search(r"[a-z]", pw): score += 1
                if re.search(r"\d", pw): score += 1
                if re.search(r"[^A-Za-z0-9]", pw): score += 1
                return score

            def score_label(s: int) -> tuple[str, str]:
                mapping = {0: ("Very Weak", "#EF4444"), 1: ("Weak", "#F97316"), 2: ("Fair", "#F59E0B"), 3: ("Good", "#EAB308"), 4: ("Strong", "#10B981"), 5: ("Very Strong", "#059669")}
                return mapping.get(s, ("", "#CBD5E1"))

            pw_score = password_score(new_pass or "")
            label, color = score_label(pw_score)
            pct = int((pw_score / 5) * 100)
            st.markdown(f"<div style='margin-top:6px;margin-bottom:6px;'>Password strength: <strong style='color:{color}'>{label}</strong></div>", unsafe_allow_html=True)
            st.markdown(f"<div style='height:10px;border-radius:6px;background:#E6E7EB;overflow:hidden'><div style='width:{pct}%;height:100%;background:{color}'></div></div>", unsafe_allow_html=True)

            email_valid = bool(re.match(r"[^@]+@[^@]+\.[^@]+", new_email or ""))
            email_exists = db.query(User).filter_by(email=new_email).first() if new_email else None
            id_exists = db.query(User).filter_by(employee_id=new_id).first() if new_id else None

            if new_email:
                if not email_valid: st.error("Please enter a valid email address.")
                elif email_exists: st.error("This email is already registered.")
                else: st.success("Email looks good.")
            if new_id:
                if id_exists: st.error("Employee ID already in use.")
                else: st.info("Employee ID available.")
            if confirm_pass:
                if new_pass != confirm_pass: st.error("Passwords do not match.")
                else: st.success("Passwords match.")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Create Account", type="primary", use_container_width=True):
                errors = []
                if not new_email or not new_pass or not new_id: errors.append("All fields are required.")
                if not email_valid: errors.append("Enter a valid email.")
                if email_exists: errors.append("Email already registered.")
                if id_exists: errors.append("Employee ID already exists.")
                if new_pass != confirm_pass: errors.append("Passwords must match.")
                if pw_score < 3: errors.append("Choose a stronger password (min 3/5).")
                
                if errors:
                    for e in errors: st.error(e)
                else:
                    hashed = bcrypt.hashpw(new_pass.encode('utf-8'), bcrypt.gensalt())
                    new_user = User(employee_id=new_id, name=new_name, email=new_email, password_hash=hashed.decode('utf-8'), role="employee")
                    db.add(new_user); db.commit()
                    st.success("Account created! You can now sign in."); st.balloons()

# --- MAIN CONTROLLER ---
def main():
    if 'user_id' in st.session_state:
        db = next(get_db())
        user = db.get(User, st.session_state['user_id'])
        if user:
            if st.session_state['role'] == 'admin': render_admin_dashboard(db)
            else: render_employee_dashboard(user, db)
        else:
            st.session_state.clear(); st.rerun()
    else:
        auth_page()

if __name__ == "__main__":
    main()