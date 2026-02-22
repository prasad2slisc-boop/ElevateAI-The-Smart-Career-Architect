import pandas as pd
import io
from datetime import datetime

# Standard Headers
HEADERS = {
    "Responsibilities": ["Responsibility", "Q1", "Q2", "Q3", "Q4"],
    "Performance Goals": ["Goal", "Metric", "Target Date", "Progress(%)", "Status"],
    "Short Term Goals": ["Short Term Goals", "Action Steps", "Progress(%)", "Status"],
    "Long Term Goals": ["Long Term Goals", "Action Steps", "Progress(%)", "Status"],
    "Role Growth": ["Current Competency", "Target Skill", "Action Steps", "Success Criteria"],
    "Training": ["Area of Focus", "Training", "Delivery Method", "Completion Date"],
    "Manager Support": ["Manager Support", "Action plan", "Progress(%)", "Status"],
    "Progress Review": ["Review Date", "Achievements", "Adjustments Needed", "Next Steps"],
    "Skill Matrix": ["Skill", "Rating", "Expected Rating", "How to achieve", "End Date"],
    "Succession": ["Work/Task", "Successive mapping"]
}

def generate_excel_bytes(user, plan):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        
        # --- 1. PREPARE DATA ---
        # Profile Data (REMOVED 'Next Review Date')
        profile_data = {
            "Field": [
                "Employee ID", "Name", "Email", "Job Title", "Department",
                "Project", "Manager", "Reviewer", "Team Lead",
                "Start Date", "Report Generated On"
            ],
            "Value": [
                user.employee_id, user.name, user.email, 
                plan.job_title or "", plan.department or "",
                plan.project or "", plan.manager or "", plan.reviewer or "", plan.team_lead or "",
                plan.start_date or "", 
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ]
        }
        
        # Map DB Tables
        data_source = {
            "Responsibilities": plan.table_responsibilities,
            "Performance Goals": plan.table_performance_goals,
            "Short Term Goals": plan.table_short_term_goals,
            "Long Term Goals": plan.table_long_term_goals,
            "Role Growth": plan.table_role_growth,
            "Training": plan.table_training,
            "Manager Support": plan.table_manager_support,
            "Progress Review": plan.table_progress_review,
            "Skill Matrix": plan.table_skill_matrix,
            "Succession": plan.table_succession_planning
        }

        # --- 2. CREATE "FULL REPORT" SHEET (Everything in one view) ---
        workbook = writer.book
        worksheet = workbook.add_worksheet("Full Report")
        writer.sheets["Full Report"] = worksheet
        
        # Format Headers
        title_fmt = workbook.add_format({'bold': True, 'font_size': 14, 'font_color': '#0052CC', 'bottom': 1})
        section_fmt = workbook.add_format({'bold': True, 'font_size': 12, 'bg_color': '#EFEFEF', 'top': 1, 'bottom': 1})
        
        row_cursor = 0
        
        # A. Write Profile
        worksheet.write(row_cursor, 0, "EMPLOYEE PROFILE", title_fmt)
        row_cursor += 2
        df_prof = pd.DataFrame(profile_data)
        df_prof.to_excel(writer, sheet_name="Full Report", startrow=row_cursor, index=False)
        row_cursor += len(df_prof) + 3 # Space after profile
        
        # B. Write Tables Stacked
        for section, cols in HEADERS.items():
            worksheet.write(row_cursor, 0, section.upper(), section_fmt)
            row_cursor += 1
            
            # Prepare Data
            raw = data_source.get(section, []) or []
            df = pd.DataFrame(raw)
            for c in cols: 
                if c not in df.columns: df[c] = ""
            df = df[cols] # Sort cols
            
            if not df.empty:
                df.to_excel(writer, sheet_name="Full Report", startrow=row_cursor, index=False)
                row_cursor += len(df) + 3
            else:
                worksheet.write(row_cursor, 0, "No data entered.")
                row_cursor += 3

        # Auto-adjust Column A (Field names)
        worksheet.set_column(0, 0, 30)
        worksheet.set_column(1, 6, 20)

        # --- 3. CREATE INDIVIDUAL TABS (Raw Data) ---
        # (We keep these for easy filtering/sorting)
        for section, cols in HEADERS.items():
            raw = data_source.get(section, []) or []
            df = pd.DataFrame(raw)
            for c in cols:
                if c not in df.columns: df[c] = ""
            df = df[cols]
            df.to_excel(writer, sheet_name=section[:31], index=False)
            _auto_adjust_columns(writer, df, section[:31])

    return output.getvalue()

def generate_all_employees_excel(employees):
    """
    Master Export for Admin
    """
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        
        # 1. Master Directory
        dir_rows = []
        for u in employees:
            p = u.career_plan
            if p:
                dir_rows.append({
                    "Employee ID": u.employee_id, "Name": u.name, "Email": u.email,
                    "Job Title": p.job_title, "Department": p.department, "Manager": p.manager
                })
        df_dir = pd.DataFrame(dir_rows)
        if df_dir.empty: df_dir = pd.DataFrame(columns=["No Employees Found"])
        df_dir.to_excel(writer, sheet_name="Master Directory", index=False)
        _auto_adjust_columns(writer, df_dir, "Master Directory")

        # 2. Combined Sheets
        for section, cols in HEADERS.items():
            combined = []
            for u in employees:
                p = u.career_plan
                if not p: continue
                
                # Fetch data dynamically
                key = f"table_{section.lower().replace(' ', '_')}"
                if section == "Role Growth": key = "table_role_growth"
                if section == "Succession": key = "table_succession_planning"
                
                data = getattr(p, key, []) or []
                for row in data:
                    new_row = {"ID": u.employee_id, "Name": u.name}
                    for c in cols: new_row[c] = row.get(c, "")
                    combined.append(new_row)
            
            final_cols = ["ID", "Name"] + cols
            df_cat = pd.DataFrame(combined) if combined else pd.DataFrame(columns=final_cols)
            # Ensure columns
            for c in final_cols:
                if c not in df_cat.columns: df_cat[c] = ""
            
            df_cat = df_cat[final_cols]
            df_cat.to_excel(writer, sheet_name=section[:31], index=False)
            _auto_adjust_columns(writer, df_cat, section[:31])

    return output.getvalue()

def _auto_adjust_columns(writer, df, sheet_name):
    worksheet = writer.sheets[sheet_name]
    for i, col in enumerate(df.columns):
        max_len = max(df[col].astype(str).map(len).max() if not df[col].empty else 0, len(str(col))) + 2
        worksheet.set_column(i, i, max_len)