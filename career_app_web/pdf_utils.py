from fpdf import FPDF
import pandas as pd

class PDF(FPDF):
    def header(self):
        # Logo or Company Name
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Career Development Plan (2026)', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 10, title, 0, 1, 'L', 1)
        self.ln(4)

    def chapter_body(self, body):
        self.set_font('Arial', '', 11)
        self.multi_cell(0, 5, body)
        self.ln()

def generate_pdf_report(user, plan):
    pdf = PDF()
    pdf.add_page()
    
    # --- 1. PROFILE SECTION ---
    pdf.chapter_title("1. Employee Profile")
    pdf.set_font('Arial', '', 10)
    
    # Create a simple table-like structure
    col_width = 90
    pdf.cell(col_width, 7, f"Name: {user.name}", 1)
    pdf.cell(col_width, 7, f"ID: {user.employee_id}", 1)
    pdf.ln()
    pdf.cell(col_width, 7, f"Role: {plan.job_title or 'N/A'}", 1)
    pdf.cell(col_width, 7, f"Department: {plan.department or 'N/A'}", 1)
    pdf.ln()
    pdf.cell(col_width, 7, f"Manager: {plan.manager or 'N/A'}", 1)
    pdf.cell(col_width, 7, f"Reviewer: {plan.reviewer or 'N/A'}", 1)
    pdf.ln(10)

    # --- 2. MANAGER COMMENTS ---
    if plan.manager_comments:
        pdf.chapter_title("2. Manager Feedback")
        pdf.set_font('Arial', 'I', 10)
        pdf.multi_cell(0, 6, plan.manager_comments)
        pdf.ln(5)

    # --- 3. GOALS SUMMARY ---
    pdf.chapter_title("3. Performance Goals")
    if plan.table_performance_goals:
        pdf.set_font('Arial', 'B', 9)
        pdf.cell(100, 7, "Goal", 1)
        pdf.cell(30, 7, "Status", 1)
        pdf.cell(30, 7, "Due Date", 1)
        pdf.ln()
        
        pdf.set_font('Arial', '', 9)
        for g in plan.table_performance_goals:
            # Simple text truncation to fit cell
            goal_txt = (g.get('Goal') or '')[:50]
            pdf.cell(100, 7, goal_txt, 1)
            pdf.cell(30, 7, str(g.get('Status') or ''), 1)
            pdf.cell(30, 7, str(g.get('Target Date') or ''), 1)
            pdf.ln()
    else:
        pdf.cell(0, 7, "No goals recorded.", 1, 1)
    
    pdf.ln(5)

    # --- 4. SIGNATURE SECTION ---
    pdf.ln(20)
    pdf.line(10, pdf.get_y(), 90, pdf.get_y())
    pdf.line(110, pdf.get_y(), 190, pdf.get_y())
    
    pdf.cell(90, 5, "Employee Signature", 0, 0, 'C')
    pdf.cell(90, 5, "Manager Signature", 0, 1, 'C')
    
    return pdf.output(dest='S').encode('latin-1')