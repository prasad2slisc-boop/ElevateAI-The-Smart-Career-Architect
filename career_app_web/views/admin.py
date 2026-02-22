import streamlit as st
import pandas as pd
import plotly.express as px
import datetime
from models import User, CareerPlan, Department, Manager, ProjectConfig
from export_utils import generate_excel_bytes, generate_all_employees_excel
from analytics_charts import render_analytics_dashboard


def render_admin_dashboard(db_session):
    # --- HEADER ---
    c_title, c_act = st.columns([6, 1])
    with c_title:
        st.title("Executive Dashboard")
        st.caption("Organization Overview & Talent Management")
    with c_act:
        if st.button("Logout", type="secondary"):
            st.session_state.clear()
            st.rerun()

    tab_overview, tab_settings = st.tabs(["Overview & Directory", "System Configuration"])

    # =========================================================
    # TAB 1: DASHBOARD
    # =========================================================
    with tab_overview:
        employees = db_session.query(User).filter(User.role == 'employee').all()
        
        # --- VIEW 1: INDIVIDUAL EMPLOYEE (Drill Down) ---
        if st.session_state.get('selected_emp_id'):
            emp_id = st.session_state['selected_emp_id']
            selected_user = db_session.query(User).filter_by(employee_id=emp_id).first()
            
            if selected_user:
                # Top Bar
                b1, b2 = st.columns([1, 6])
                with b1:
                    if st.button("Back", type="secondary"):
                        st.session_state['selected_emp_id'] = None
                        st.rerun()
                with b2:
                    st.subheader(f"Managing: {selected_user.name}")

                plan = selected_user.career_plan
                
                # 1. FULL PROFILE CARD
                with st.container(border=True):
                    c_img, c_info, c_details = st.columns([1, 3, 3])
                    
                    with c_img:
                        if plan.profile_image:
                            st.image(f"data:image/png;base64,{plan.profile_image}", width=100)
                        else:
                            st.markdown('<div style="width:100px;height:100px;background:#E5E7EB;border-radius:50%;"></div>', unsafe_allow_html=True)
                    
                    with c_info:
                        st.markdown(f"**{selected_user.name}**")
                        st.caption(f"ID: {selected_user.employee_id}")
                        st.text(f"Role: {plan.job_title or 'N/A'}")
                        st.text(f"Dept: {plan.department or 'N/A'}")
                        st.text(f"Email: {selected_user.email}")

                    with c_details:
                        st.text(f"Manager: {plan.manager or 'N/A'}")
                        st.text(f"Project: {plan.project or 'N/A'}")
                        st.text(f"Reviewer: {plan.reviewer or 'N/A'}")
                        st.text(f"Team Lead: {plan.team_lead or 'N/A'}")
                        data_bytes = generate_excel_bytes(selected_user, plan)
                        st.download_button("Download Profile", data_bytes, f"Profile_{selected_user.employee_id}.xlsx", use_container_width=True)

                # 2. MANAGER FEEDBACK
                st.markdown("##### Manager Feedback")
                with st.container(border=True):
                    current_comments = plan.manager_comments or ""
                    new_comments = st.text_area("Write official feedback (visible to employee):", value=current_comments, height=100)
                    if st.button("Save Feedback", type="primary"):
                        plan.manager_comments = new_comments
                        db_session.commit()
                        st.success("Feedback sent successfully.")

                # 3. FULL ANALYTICS DASHBOARD
                render_analytics_dashboard(plan, selected_user)

                # 4. DETAILED DATA TABLES (Read-Only)
                st.markdown("##### Detailed Records")
                tabs = st.tabs([
                    "Responsibilities", "Perf. Goals", "Short Term", "Long Term",
                    "Role Growth", "Training", "Support", "Review", "Skill Matrix", "Succession"
                ])

                def show_table(tab, data, cols):
                    with tab:
                        if data:
                            df = pd.DataFrame(data)
                            for c in cols: 
                                if c not in df.columns: df[c] = None
                            st.dataframe(df[cols], use_container_width=True, hide_index=True)
                        else:
                            st.caption("No records.")

                show_table(tabs[0], plan.table_responsibilities, ["Responsibility", "Q1", "Q2", "Q3", "Q4"])
                show_table(tabs[1], plan.table_performance_goals, ["Goal", "Metric", "Target Date", "Progress(%)", "Status"])
                show_table(tabs[2], plan.table_short_term_goals, ["Short Term Goals", "Action Steps", "Progress(%)", "Status"])
                show_table(tabs[3], plan.table_long_term_goals, ["Long Term Goals", "Action Steps", "Progress(%)", "Status"])
                show_table(tabs[4], plan.table_role_growth, ["Current Competency", "Target Skill", "Action Steps", "Success Criteria"])
                show_table(tabs[5], plan.table_training, ["Area of Focus", "Training", "Delivery Method", "Completion Date"])
                show_table(tabs[6], plan.table_manager_support, ["Manager Support", "Action plan", "Progress(%)", "Status"])
                show_table(tabs[7], plan.table_progress_review, ["Review Date", "Achievements", "Adjustments Needed", "Next Steps"])
                show_table(tabs[8], plan.table_skill_matrix, ["Skill", "Rating", "Expected Rating", "How to achieve", "End Date"])
                show_table(tabs[9], plan.table_succession_planning, ["Work/Task", "Successive mapping"])

        # --- VIEW 2: MAIN DIRECTORY ---
        else:
            # METRICS
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Headcount", len(employees))
            unique_depts = set([e.career_plan.department for e in employees if e.career_plan and e.career_plan.department])
            m2.metric("Departments", len(unique_depts))
            m3.metric("System Health", "Operational")
            
            st.divider()
            
            # SEARCH BAR & EXPORT
            c_search, c_filter, c_export = st.columns([3, 1.5, 1.5])
            with c_search:
                search_term = st.text_input("Search Directory", placeholder="Name or ID...", label_visibility="collapsed")
            with c_filter:
                dept_list = ["All Departments"] + sorted(list(unique_depts))
                dept_filter = st.selectbox("Filter", dept_list, label_visibility="collapsed")
            with c_export:
                all_data = generate_all_employees_excel(employees)
                st.download_button("Export Directory", all_data, "Master_Directory.xlsx", use_container_width=True)

            # FILTER LOGIC
            filtered = employees
            if search_term:
                term = search_term.lower()
                filtered = [e for e in filtered if term in e.name.lower() or term in e.employee_id.lower()]
            if dept_filter != "All Departments":
                filtered = [e for e in filtered if e.career_plan.department == dept_filter]

            # GRID DISPLAY
            if not filtered:
                st.info("No records found.")
            else:
                cols = st.columns(3)
                for idx, emp in enumerate(filtered):
                    p = emp.career_plan
                    with cols[idx % 3]:
                        with st.container(border=True):
                            c1, c2 = st.columns([1, 3])
                            with c1:
                                if p and p.profile_image:
                                    st.image(f"data:image/png;base64,{p.profile_image}", width=50)
                                else:
                                    st.markdown('<div style="width:50px;height:50px;background:#E5E7EB;border-radius:50%;"></div>', unsafe_allow_html=True)
                            with c2:
                                st.markdown(f"**{emp.name}**")
                                st.caption(f"{p.job_title or 'No Title'}")
                            
                            if st.button("View Profile", key=f"btn_{emp.id}", use_container_width=True):
                                st.session_state['selected_emp_id'] = emp.employee_id
                                st.rerun()

    # =========================================================
    # TAB 2: SETTINGS
    # =========================================================
    with tab_settings:
        st.subheader("System Configuration")
        c1, c2, c3 = st.columns(3)
        
        with c1:
            st.markdown("**Departments**")
            new_dept = st.text_input("New Department Name")
            if st.button("Add Dept"):
                if new_dept:
                    db_session.add(Department(name=new_dept))
                    db_session.commit()
                    st.rerun()
            for d in db_session.query(Department).all():
                st.text(f"- {d.name}")

        with c2:
            st.markdown("**Managers**")
            
            # 1. Input to ADD a new manager
            new_mgr = st.text_input("New Manager Name")
            if st.button("Add Manager"):
                # Check if it's not empty and doesn't already exist
                if new_mgr and not db_session.query(Manager).filter_by(name=new_mgr).first():
                    db_session.add(Manager(name=new_mgr))
                    db_session.commit()
                    st.rerun()
            
            st.markdown("---")
            st.caption("Existing Managers (Click ✕ to remove)")
            
            # 2. Loop to display and REMOVE managers
            for m in db_session.query(Manager).all():
                col_name, col_btn = st.columns([4, 1])
                
                # Display the name
                col_name.markdown(f"<div style='margin-top: 8px;'>• {m.name}</div>", unsafe_allow_html=True)
                
                # The 'key' must be unique for every button, so we use the manager's DB ID
                if col_btn.button("✕", key=f"del_m_{m.id}"):
                    db_session.delete(m)
                    db_session.commit()
                    st.rerun()

        with c3:
            st.markdown("**Project-to-Lead Mapping**")
            
            # Add new mapping
            new_proj = st.text_input("Project Name")
            new_lead = st.text_input("Team Lead Name")
            if st.button("Add Project"):
                if new_proj and new_lead:
                    existing = db_session.query(ProjectConfig).filter_by(project_name=new_proj).first()
                    if existing:
                        st.error(f"Project '{new_proj}' already exists.")
                    else:
                        db_session.add(ProjectConfig(project_name=new_proj, team_lead=new_lead))
                        db_session.commit()
                        st.rerun()
            
            st.markdown("---")
            st.caption("Existing Projects (Click ✕ to remove)")
            
            # Display existing projects
            for p in db_session.query(ProjectConfig).order_by(ProjectConfig.project_name).all():
                col_proj, col_lead, col_btn = st.columns([2, 2, 1])
                
                col_proj.markdown(f"<div style='margin-top: 8px;'><b>{p.project_name}</b></div>", unsafe_allow_html=True)
                col_lead.markdown(f"<div style='margin-top: 8px;'>{p.team_lead}</div>", unsafe_allow_html=True)
                
                if col_btn.button("✕", key=f"del_p_{p.id}"):
                    db_session.delete(p)
                    db_session.commit()
                    st.rerun()