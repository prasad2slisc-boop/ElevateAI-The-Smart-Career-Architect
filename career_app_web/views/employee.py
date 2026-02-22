import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime
import time
import base64
from models import CareerPlan, Department, Manager, User, ProjectConfig
from export_utils import generate_excel_bytes

try:
    from pdf_utils import generate_pdf_report
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


# ─────────────────────────────────────────────────────────────
# SHARED UTILITIES
# ─────────────────────────────────────────────────────────────

def _safe_num(series):
    return pd.to_numeric(series, errors="coerce").fillna(0)

def _chart_base(height=320):
    return dict(
        height=height,
        margin=dict(t=48, b=16, l=16, r=16),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", size=11, color="#334155"),
        legend=dict(orientation="h", y=-0.22, font_size=10, bgcolor="rgba(0,0,0,0)"),
    )

STATUS_COLOR = {
    "Completed":   "#059669",
    "In Progress": "#2563EB",
    "Not Started": "#94A3B8",
    "Done":        "#059669",
    "Active":      "#2563EB",
    "Pending":     "#F59E0B",
    "Unknown":     "#CBD5E1",
}

BLUE_SCALE = ["#1E3A8A","#1E40AF","#2563EB","#3B82F6","#60A5FA","#93C5FD","#BFDBFE"]


# ─────────────────────────────────────────────────────────────
# INLINE CSS
# ─────────────────────────────────────────────────────────────

def _inject_css():
    st.markdown("""
    <style>

    .sec-label {
        font-size: 0.68rem; font-weight: 700; text-transform: uppercase;
        letter-spacing: 0.09em; color: #94A3B8; margin: 0 0 4px 0;
    }

    /* ── DETAIL CARD ── */
    .detail-card {
        background: #FFFFFF; border: 1px solid #E2E8F0;
        border-radius: 10px; padding: 14px 16px; min-height: 68px;
    }
    .detail-card .label {
        font-size: 0.68rem; font-weight: 700; text-transform: uppercase;
        letter-spacing: 0.08em; color: #94A3B8; margin-bottom: 4px;
    }
    .detail-card .value { font-size: 0.92rem; font-weight: 600; color: #0F172A; word-break: break-word; }
    .detail-card .value.muted { color: #CBD5E1; font-weight: 400; font-style: italic; }

    /* ── PROFILE ── */
    .profile-panel {
        background: #FFFFFF; border: 1px solid #E2E8F0;
        border-radius: 14px; overflow: hidden;
        box-shadow: 0 2px 12px rgba(15,23,42,0.06);
    }
    .profile-stripe {
        height: 6px;
        background: linear-gradient(90deg, #1E40AF 0%, #3B82F6 60%, #93C5FD 100%);
    }
    .profile-inner { padding: 20px 24px 24px; }

    /* ── AVATAR: passport-style photo centered in a white box that fills the column ── */
    .avatar-box {
        width: 100%;
        min-height: 320px; /* ensures the left column looks filled and matches right-side content */
        display: flex; align-items: center; justify-content: center;
        background: #FFFFFF; border-radius: 12px; padding: 12px;
        box-shadow: none;
    }
    .avatar-passport {
        width: 150px; height: 200px; /* passport-style portrait */
        border-radius: 6px; border: 2px solid #E2E8F0;
        object-fit: cover; display: block; box-shadow: 0 4px 12px rgba(15,23,42,0.06);
        background: #F8FAFC;
    }
    .avatar-initials {
        width: 150px; height: 200px; border-radius: 6px;
        display: flex; align-items: center; justify-content: center;
        background: #FFFFFF; color: #1F2937; font-size: 3rem; font-weight: 700;
        border: 2px solid #E2E8F0; box-shadow: 0 4px 12px rgba(15,23,42,0.04);
    }

    /* ── NAME ── */
    .emp-name {
        font-family: 'DM Serif Display', serif; font-size: 1.45rem;
        color: #0F172A; margin: 0 0 2px 0; line-height: 1.15;
    }
    .emp-sub { font-size: 0.8rem; color: #64748B; margin: 0 0 10px 0; }

    /* ── BADGES ── */
    .badge {
        display: inline-block; padding: 3px 10px; border-radius: 999px;
        font-size: 0.7rem; font-weight: 700; letter-spacing: 0.04em;
        text-transform: uppercase; margin-right: 4px;
    }
    .badge-blue  { background:#EFF6FF; color:#1E40AF; border:1px solid #BFDBFE; }
    .badge-green { background:#ECFDF5; color:#065F46; border:1px solid #6EE7B7; }
    .badge-slate { background:#F8FAFC; color:#475569; border:1px solid #E2E8F0; }

    /* ── KPI CARD ── */
    .kpi-card {
        background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;
        padding: 18px 16px 14px; position: relative; overflow: hidden;
        box-shadow: 0 1px 4px rgba(15,23,42,0.05);
    }
    .kpi-card::after {
        content: ''; position: absolute; bottom: 0; left: 0; right: 0; height: 3px;
        background: linear-gradient(90deg,#1E40AF,#3B82F6);
        border-radius: 0 0 12px 12px;
    }
    .kpi-label { font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #94A3B8; margin-bottom: 6px; }
    .kpi-value { font-family: 'DM Serif Display', serif; font-size: 2rem; color: #0F172A; line-height: 1; margin-bottom: 2px; }
    .kpi-sub   { font-size: 0.72rem; color: #64748B; }

    /* ── CHART DESCRIPTION ── */
    .chart-desc { font-size: 0.78rem; color: #94A3B8; margin: 0 0 10px 0; line-height: 1.5; }

    /* ── DIVIDER ── */
    .slim-divider { border: none; border-top: 1px solid #F1F5F9; margin: 20px 0; }

    /* ── FILE UPLOADER (TINY, CENTERED PILL) ── */
    [data-testid="stFileUploader"] {
        margin-top: -12px !important; /* Aggressively pulls the button up */
        margin-bottom: 0 !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        padding: 0 !important;
        border: none !important;
        background-color: transparent !important;
        min-height: 0 !important;
        display: flex !important;
        justify-content: center !important; /* Centers the button horizontally */
    }
    
    /* Hide EVERYTHING inside the dropzone EXCEPT the button */
    [data-testid="stFileUploaderDropzone"] > div > *:not(button) {
        display: none !important;
    }
    
    /* Style the Browse button to look like a tiny, centered pill */
    [data-testid="stFileUploaderDropzone"] button {
        width: auto !important; /* No longer takes up the whole width */
        min-width: 110px !important;
        margin: 0 auto !important; 
        padding: 4px 14px !important; /* Very small padding */
        background: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        color: #64748B !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.65rem !important; /* Tiny, elegant font size */
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        border-radius: 999px !important; /* Makes it a perfectly round pill */
        box-shadow: 0 2px 6px rgba(15,23,42,0.06) !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stFileUploaderDropzone"] button:hover {
        background: #F8FAFC !important;
        color: #0F112A !important;
        border-color: #94A3B8 !important;
        transform: translateY(-1px);
    }

    </style>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# DETAIL CARD
# ─────────────────────────────────────────────────────────────

def _detail_card(label, value):
    val_cls = "value" if value and value != "Not Set" else "value muted"
    display = value if value and value != "Not Set" else "Not set"
    st.markdown(
        f'<div class="detail-card"><div class="label">{label}</div>'
        f'<div class="{val_cls}">{display}</div></div>',
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────────────────────
# TABLE SECTION
# ─────────────────────────────────────────────────────────────

def render_table_section(title, key, columns, current_data, config=None, help_text=None):
    st.subheader(title)
    if help_text:
        st.info(help_text)
    if current_data:
        df = pd.DataFrame(current_data)
        for col in columns:
            if col not in df.columns: df[col] = None
        df = df[columns]
    else:
        df = pd.DataFrame(columns=columns)
    if config:
        for col_name in config.keys():
            is_date = "DateColumn" in str(type(config[col_name]))
            if (is_date or "Date" in col_name) and col_name in df.columns:
                df[col_name] = pd.to_datetime(df[col_name], errors="coerce")
    try:
        return st.data_editor(df, num_rows="dynamic", column_config=config,
                              use_container_width=True, key=key)
    except Exception as e:
        st.warning(f"Table error: {e}")
        st.dataframe(df)
        return df


# ─────────────────────────────────────────────────────────────
# PROFILE — CARD GRID
# ─────────────────────────────────────────────────────────────

def _render_profile(user, plan, db_session, all_depts, all_mgrs):

    # Get projects from database
    project_configs = db_session.query(ProjectConfig).order_by(ProjectConfig.project_name).all()
    project_options = [p.project_name for p in project_configs]
    
    # Build a lookup map: project_name -> team_lead
    project_to_lead_map = {p.project_name: p.team_lead for p in project_configs}
    
    reviewer_options = ["Moon Bong Kang","Vinod","Shivashankar","Other"]

    # Default return values so they always exist
    new_title = plan.job_title  or ""
    new_dept  = all_depts[0]
    new_proj  = project_options[0] if project_options else ""
    new_mgr   = all_mgrs[0]
    new_rev   = reviewer_options[0]
    new_lead  = project_to_lead_map.get(plan.project, "") if plan.project else ""  # Auto-mapped from project
    new_start = None

    st.markdown('<div class="profile-panel"><div class="profile-stripe"></div><div class="profile-inner">', unsafe_allow_html=True)

    left_col, right_col = st.columns([1, 4], gap="large")

    with left_col:
        if plan.profile_image:
            st.markdown(
                f'<div class="avatar-box"><img class="avatar-passport" src="data:image/jpeg;base64,{plan.profile_image}"></div>',
                unsafe_allow_html=True
            )
        else:
            initials = "".join(n[0].upper() for n in user.name.split()[:2])
            st.markdown(f'<div class="avatar-box"><div class="avatar-initials">{initials}</div></div>', unsafe_allow_html=True)

        uploaded = st.file_uploader("Photo", type=["png","jpg","jpeg"],
                                    label_visibility="collapsed", key="photo_up")
        if uploaded:
            plan.profile_image = base64.b64encode(uploaded.getvalue()).decode()
            db_session.commit()
            st.rerun()

    with right_col:
        dept_display = plan.department or ""
        role_display = plan.job_title  or ""
        sub_parts    = [x for x in [role_display, dept_display, f"ID: {user.employee_id}"] if x]
        st.markdown(f'<p class="emp-name">{user.name}</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="emp-sub">{" &nbsp;·&nbsp; ".join(sub_parts)}</p>', unsafe_allow_html=True)

        badges_html = ""
        if plan.project:    badges_html += f'<span class="badge badge-blue">{plan.project}</span> '
        if plan.manager:    badges_html += f'<span class="badge badge-slate">Mgr: {plan.manager}</span> '
        if plan.start_date: badges_html += f'<span class="badge badge-green">Since {plan.start_date}</span>'
        if badges_html:
            st.markdown(badges_html, unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        # Row 1 of detail cards
        g1, g2, g3, g4 = st.columns(4)
        with g1: _detail_card("Email",       user.email or "Not Set")
        with g2: _detail_card("Job Title",   plan.job_title   or "Not Set")
        with g3: _detail_card("Department",  plan.department  or "Not Set")
        with g4: _detail_card("Employee ID", user.employee_id)

        # Row 2 of detail cards
        g5, g6, g7, g8 = st.columns(4)
        with g5: _detail_card("Project",   plan.project   or "Not Set")
        with g6: _detail_card("Manager",   plan.manager   or "Not Set")
        with g7: _detail_card("Reviewer",  plan.reviewer  or "Not Set")
        with g8: _detail_card("Team Lead", plan.team_lead or "Not Set")

    st.markdown("</div></div>", unsafe_allow_html=True)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Edit expander ──
    with st.expander("Edit Profile Details", expanded=False):
        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        with r1c1:
            new_email = st.text_input("Email", value=user.email or "")
            if new_email and new_email != user.email:
                ex = db_session.query(User).filter_by(email=new_email).first()
                if ex and ex.id != user.id: st.error("Email already in use.")
                else:
                    user.email = new_email
                    db_session.commit()
        with r1c2:
            new_title = st.text_input("Job Title", value=plan.job_title or "")
        with r1c3:
            idx = all_depts.index(plan.department) if plan.department in all_depts else 0
            new_dept = st.selectbox("Department", all_depts, index=idx)
        with r1c4:
            st.text_input("Employee ID", value=user.employee_id, disabled=True)

        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        with r2c1:
            idx = project_options.index(plan.project) if plan.project in project_options else 0
            new_proj = st.selectbox("Project", project_options, index=idx, key="proj_select")
            # Auto-update the team lead when project changes
            new_lead = project_to_lead_map.get(new_proj, "")
        with r2c2:
            idx = all_mgrs.index(plan.manager) if plan.manager in all_mgrs else 0
            new_mgr = st.selectbox("Manager", all_mgrs, index=idx)
        with r2c3:
            idx = reviewer_options.index(plan.reviewer) if plan.reviewer in reviewer_options else 0
            new_rev = st.selectbox("Reviewer", reviewer_options, index=idx)
        with r2c4:
            # Team Lead is now read-only and auto-assigned based on project
            st.text_input("Team Lead", value=new_lead, disabled=True, 
                         help="Auto-assigned based on selected project. Configure in System Settings.")

        r3c1, _, __, ___ = st.columns(4)
        with r3c1:
            d_val = None
            if plan.start_date:
                try:
                    d_val = datetime.datetime.strptime(str(plan.start_date).split()[0], "%Y-%m-%d").date()
                except Exception:
                    pass
            new_start = st.date_input("Start Date", value=d_val)

    return dict(new_title=new_title, new_dept=new_dept, new_proj=new_proj,
                new_mgr=new_mgr, new_rev=new_rev, new_lead=new_lead, new_start=new_start)


# ─────────────────────────────────────────────────────────────
# KPI STRIP
# ─────────────────────────────────────────────────────────────

def _render_kpis(plan):
    perf  = plan.table_performance_goals or []
    short = plan.table_short_term_goals  or []
    long  = plan.table_long_term_goals   or []
    train = plan.table_training          or []
    skill = plan.table_skill_matrix      or []

    total_goals = len(perf) + len(short) + len(long)
    completed  = sum(1 for r in perf  if str(r.get("Status","")).strip() == "Completed")
    completed += sum(1 for r in short+long if str(r.get("Status","")).strip() in ("Done","Completed"))

    prog_vals = []
    for r in perf + short + long + (plan.table_manager_support or []):
        try: prog_vals.append(float(r.get("Progress(%)", 0) or 0))
        except: pass
    avg_prog = round(sum(prog_vals)/len(prog_vals)) if prog_vals else 0

    skill_closed = "—"
    if skill:
        df_sk = pd.DataFrame(skill)
        if {"Rating","Expected Rating"}.issubset(df_sk.columns):
            df_sk["Rating"]          = _safe_num(df_sk["Rating"])
            df_sk["Expected Rating"] = _safe_num(df_sk["Expected Rating"])
            gap   = (df_sk["Expected Rating"]-df_sk["Rating"]).clip(0).sum()
            denom = df_sk["Expected Rating"].sum()
            skill_closed = f"{max(0,round((1-gap/denom)*100))}%" if denom else "—"

    tr_done = sum(1 for r in train if str(r.get("Completion Date","")).strip() not in ["","None","nan"])
    reviews = len(plan.table_progress_review or [])

    kpis = [
        ("Total Goals",          str(total_goals),          "across all plan sections"),
        ("Goals Completed",      str(completed),            f"of {total_goals} total"),
        ("Avg Progress",         f"{avg_prog}%",            "across all sections"),
        ("Skill Gap Closed",     str(skill_closed),         "of expected skill level"),
        ("Trainings Scheduled",  f"{tr_done}/{len(train)}", "with completion dates"),
        ("Progress Reviews",     str(reviews),              "recorded reviews"),
    ]

    cols = st.columns(6)
    for col, (label, value, sub) in zip(cols, kpis):
        with col:
            st.markdown(
                f'<div class="kpi-card">'
                f'<div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div>'
                f'<div class="kpi-sub">{sub}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

# ─────────────────────────────────────────────────────────────
# ANALYTICS
# ─────────────────────────────────────────────────────────────

def _render_analytics(plan):
    perf  = plan.table_performance_goals or []
    skill = plan.table_skill_matrix      or []
    short = plan.table_short_term_goals  or []
    long  = plan.table_long_term_goals   or []
    train = plan.table_training          or []
    mgr   = plan.table_manager_support   or []
    rev   = plan.table_progress_review   or []

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Goal Overview", "Skill Analysis", "Roadmap", "Training", "Progress & Reviews"
    ])

    # ── TAB 1: GOAL OVERVIEW ──
    with tab1:
        if not perf and not short and not long:
            st.info("No goal data entered yet.")
        else:
            col1, col2 = st.columns(2, gap="medium")

            with col1:
                if perf:
                    df = pd.DataFrame(perf)
                    if "Status" not in df.columns: df["Status"] = "Unknown"
                    if "Goal"   not in df.columns: df["Goal"]   = "—"
                    df["Status"] = df["Status"].fillna("Unknown")

                    sc = df["Status"].value_counts().reset_index()
                    sc.columns = ["Status","Count"]
                    colors = [STATUS_COLOR.get(s,"#CBD5E1") for s in sc["Status"]]
                    hover  = ["<br>".join(f"· {g}" for g in df[df["Status"]==s]["Goal"].tolist()[:10])
                              for s in sc["Status"]]

                    fig = go.Figure(go.Pie(
                        labels=sc["Status"], values=sc["Count"],
                        hole=0.58, marker_colors=colors,
                        textinfo="label+percent",
                        customdata=hover,
                        hovertemplate="<b>%{label}</b><br>%{value} goal(s) — %{percent}<br><br>%{customdata}<extra></extra>",
                        pull=[0.05 if s=="Completed" else 0 for s in sc["Status"]]
                    ))
                    fig.add_annotation(
                        text=f"<b>{len(df)}</b><br>Goals",
                        x=0.5, y=0.5, showarrow=False, font_size=14
                    )
                    fig.update_layout(
                        title=dict(text="Performance Goal Status", font_size=13, x=0, font_color="#334155"),
                        **_chart_base(320)
                    )
                    st.markdown('<p class="chart-desc">Hover each slice to see which goals belong to that status. The completed slice is pulled out.</p>', unsafe_allow_html=True)
                    st.plotly_chart(fig, use_container_width=True)

            with col2:
                rows = []
                for r in perf:
                    rows.append({"Section":"Performance","Status":r.get("Status","Unknown"),"Goal":r.get("Goal","—")})
                for r in short:
                    rows.append({"Section":"Short Term","Status":r.get("Status","Unknown"),"Goal":r.get("Short Term Goals","—")})
                for r in long:
                    rows.append({"Section":"Long Term","Status":r.get("Status","Unknown"),"Goal":r.get("Long Term Goals","—")})

                if rows:
                    df_all = pd.DataFrame(rows)
                    grp = df_all.groupby(["Section","Status"]).agg(
                        Count=("Goal","count"),
                        Goals=("Goal", lambda x: "<br>".join(f"· {g}" for g in x))
                    ).reset_index()

                    fig2 = px.bar(grp, x="Count", y="Section", color="Status",
                                  orientation="h", barmode="stack",
                                  color_discrete_map=STATUS_COLOR, text="Count",
                                  custom_data=["Goals","Status"])
                    fig2.update_traces(
                        textposition="inside", textfont_size=11,
                        hovertemplate="<b>%{customdata[1]}</b> in %{y}<br>%{x} goal(s)<br><br>%{customdata[0]}<extra></extra>"
                    )
                    fig2.update_layout(
                        title=dict(text="Goals by Section & Status", font_size=13, x=0, font_color="#334155"),
                        xaxis=dict(title="Number of Goals", gridcolor="#F1F5F9"),
                        yaxis_title="",
                        **_chart_base(320)
                    )
                    st.markdown('<p class="chart-desc">Hover a segment to see exactly which goals fall in that category and section.</p>', unsafe_allow_html=True)
                    st.plotly_chart(fig2, use_container_width=True)

            # Progress bars
            prog_map = {
                "Performance Goals": (perf,  "Progress(%)"),
                "Short Term Goals":  (short, "Progress(%)"),
                "Long Term Goals":   (long,  "Progress(%)"),
                "Manager Support":   (mgr,   "Progress(%)"),
            }
            prog_rows = []
            for label, (data, col) in prog_map.items():
                if data:
                    df_tmp = pd.DataFrame(data)
                    if col in df_tmp.columns:
                        vals = _safe_num(df_tmp[col])
                        if len(vals): prog_rows.append({"Section":label,"Avg":round(vals.mean(),1)})

            if prog_rows:
                df_prog = pd.DataFrame(prog_rows).sort_values("Avg", ascending=True)
                df_prog["Color"] = df_prog["Avg"].apply(
                    lambda v: "#059669" if v>=70 else "#2563EB" if v>=40 else "#F59E0B"
                )
                fig3 = go.Figure()
                fig3.add_trace(go.Bar(
                    y=df_prog["Section"], x=[100]*len(df_prog), orientation="h",
                    marker_color="#F8FAFC", showlegend=False, hoverinfo="skip", width=0.5
                ))
                for _, row in df_prog.iterrows():
                    fig3.add_trace(go.Bar(
                        y=[row["Section"]], x=[row["Avg"]], orientation="h",
                        marker_color=row["Color"],
                        text=f"  {row['Avg']}%", textposition="outside", textfont_size=12,
                        showlegend=False,
                        hovertemplate=f"<b>{row['Section']}</b><br>Average: {row['Avg']}%<extra></extra>",
                        width=0.5
                    ))
                fig3.update_layout(
                    barmode="overlay",
                    title=dict(text="Average Completion Progress by Section", font_size=13, x=0, font_color="#334155"),
                    xaxis=dict(range=[0,118], ticksuffix="%", gridcolor="#F1F5F9", title=""),
                    yaxis_title="",
                    **_chart_base(220)
                )
                st.markdown('<p class="chart-desc" style="margin-top:12px">Green = on track (70%+)  ·  Blue = progressing (40–69%)  ·  Amber = needs attention (&lt;40%).</p>', unsafe_allow_html=True)
                st.plotly_chart(fig3, use_container_width=True)


    # ── TAB 2: SKILL ANALYSIS ──
    with tab2:
        if not skill:
            st.info("No skill matrix data entered yet.")
        else:
            df_sk = pd.DataFrame(skill)
            needed = {"Skill","Rating","Expected Rating"}
            if not needed.issubset(df_sk.columns):
                st.warning("Skill Matrix needs Skill, Rating, and Expected Rating columns.")
            else:
                df_sk["Rating"]          = _safe_num(df_sk["Rating"])
                df_sk["Expected Rating"] = _safe_num(df_sk["Expected Rating"])
                df_sk["Gap"]             = (df_sk["Expected Rating"]-df_sk["Rating"]).clip(0)
                df_sk["Achieved %"]      = df_sk.apply(
                    lambda r: round((r["Rating"]/r["Expected Rating"])*100)
                    if r["Expected Rating"]>0 else 100, axis=1
                ).clip(0,100)

                col_a, col_b = st.columns(2, gap="medium")

                with col_a:
                    df_melt = df_sk[["Skill","Rating","Expected Rating"]].melt(
                        id_vars="Skill", var_name="Type", value_name="Score"
                    )
                    fig = px.bar(df_melt, x="Score", y="Skill", color="Type",
                                 barmode="group", orientation="h",
                                 color_discrete_map={"Rating":"#3B82F6","Expected Rating":"#1E3A8A"},
                                 text="Score")
                    fig.update_traces(
                        textposition="outside", textfont_size=10,
                        hovertemplate="<b>%{y}</b><br>%{data.name}: %{x}<extra></extra>"
                    )
                    fig.update_layout(
                        title=dict(text="Current vs Expected Skill Rating", font_size=13, x=0, font_color="#334155"),
                        xaxis=dict(range=[0,6.5], title="Rating (0–5)", gridcolor="#F1F5F9"),
                        yaxis_title="",
                        **_chart_base(max(300, len(df_sk)*52))
                    )
                    st.markdown('<p class="chart-desc">Light blue = current rating. Dark blue = expected level. The gap between them is where development is needed.</p>', unsafe_allow_html=True)
                    st.plotly_chart(fig, use_container_width=True)

                with col_b:
                    if len(df_sk) >= 3:
                        skills_list = df_sk["Skill"].tolist()
                        r_cur = df_sk["Rating"].tolist()
                        r_exp = df_sk["Expected Rating"].tolist()

                        fig2 = go.Figure()
                        fig2.add_trace(go.Scatterpolar(
                            r=r_exp + [r_exp[0]], theta=skills_list + [skills_list[0]],
                            fill="toself", fillcolor="rgba(30,58,138,0.08)",
                            line=dict(color="#152349", width=2, dash="dot"),
                            name="Expected Rating",
                            hovertemplate="<b>%{theta}</b><br>Expected: %{r}<extra></extra>"
                        ))
                        fig2.add_trace(go.Scatterpolar(
                            r=r_cur + [r_cur[0]], theta=skills_list + [skills_list[0]],
                            fill="toself", fillcolor="rgba(59,130,246,0.25)",
                            line=dict(color="#3B82F6", width=2.5),
                            name="Current Rating",
                            hovertemplate="<b>%{theta}</b><br>Current: %{r}<extra></extra>"
                        ))
                        fig2.update_layout(
                            polar=dict(
                                radialaxis=dict(visible=True, range=[0,5],
                                                tickfont_size=9, gridcolor="#E2E8F0",
                                                tickvals=[1,2,3,4,5]),
                                angularaxis=dict(tickfont_size=10)
                            ),
                            title=dict(text="Skill Gap Radar", font_size=13, x=0, font_color="#334155"),
                            showlegend=True,
                            **_chart_base(360)
                        )
                        st.markdown('<p class="chart-desc">Blue fill = current skills. Dotted outline = expected level. Gaps between the two shapes show development priorities.</p>', unsafe_allow_html=True)
                        st.plotly_chart(fig2, use_container_width=True)
                    else:
                        st.info("Add at least 3 skills to show the radar chart.")

                st.markdown("**Skill Gap Detail — sorted by highest priority**")
                df_disp = df_sk[["Skill","Rating","Expected Rating","Gap","Achieved %"]].copy()
                df_disp["Achieved %"] = df_disp["Achieved %"].astype(str) + "%"
                df_disp = df_disp.sort_values("Gap", ascending=False).reset_index(drop=True)
                st.dataframe(df_disp, use_container_width=True, hide_index=True)
                st.caption("Skills at the top need the most immediate development focus.")


    # ── TAB 3: ROADMAP ──
    with tab3:
        gantt = []
        for r in perf:
            if r.get("Target Date") and r.get("Goal"):
                gantt.append({"Task":r["Goal"][:55],"Start":str(datetime.date.today()),
                              "Finish":str(r["Target Date"]),"Type":"Performance Goal",
                              "Status":r.get("Status","—"),"Progress":r.get("Progress(%)","—")})
        for r in short:
            if r.get("Short Term Goals"):
                gantt.append({"Task":r["Short Term Goals"][:55],"Start":str(datetime.date.today()),
                              "Finish":str(datetime.date.today()+datetime.timedelta(days=90)),
                              "Type":"Short Term","Status":r.get("Status","—"),"Progress":r.get("Progress(%)","—")})
        for r in long:
            if r.get("Long Term Goals"):
                gantt.append({"Task":r["Long Term Goals"][:55],"Start":str(datetime.date.today()),
                              "Finish":str(datetime.date.today()+datetime.timedelta(days=365)),
                              "Type":"Long Term","Status":r.get("Status","—"),"Progress":r.get("Progress(%)","—")})

        if not gantt:
            st.info("Add Target Dates to Performance Goals to generate the roadmap.")
        else:
            df_g = pd.DataFrame(gantt)
            df_g["Start"]  = pd.to_datetime(df_g["Start"],  errors="coerce")
            df_g["Finish"] = pd.to_datetime(df_g["Finish"], errors="coerce")
            df_g = df_g.dropna(subset=["Start","Finish"])
            df_g = df_g[df_g["Finish"] > df_g["Start"]]
            if not df_g.empty:
                fig = px.timeline(df_g, x_start="Start", x_end="Finish", y="Task", color="Type",
                                  color_discrete_map={"Performance Goal":"#1E40AF","Short Term":"#3B82F6","Long Term":"#60A5FA"},
                                  custom_data=["Type","Status","Progress"])
                fig.update_traces(hovertemplate=(
                    "<b>%{y}</b><br>Type: %{customdata[0]}<br>"
                    "Status: %{customdata[1]}<br>Progress: %{customdata[2]}%<extra></extra>"
                ))
                fig.update_yaxes(autorange="reversed")
                fig.update_layout(
                    title=dict(text="Full Goal Roadmap Timeline", font_size=13, x=0, font_color="#334155"),
                    xaxis=dict(gridcolor="#F1F5F9", title=""),
                    yaxis_title="",
                    **_chart_base(max(320, len(df_g)*36))
                )
                st.markdown('<p class="chart-desc">Hover any bar for full goal details. Performance = actual target date, Short Term = 90 days, Long Term = 1 year.</p>', unsafe_allow_html=True)
                st.plotly_chart(fig, use_container_width=True)


    # ── TAB 4: TRAINING ──
    with tab4:
        if not train:
            st.info("No training records entered yet.")
        else:
            df_tr = pd.DataFrame(train)
            col_t1, col_t2 = st.columns(2, gap="medium")

            with col_t1:
                if "Delivery Method" in df_tr.columns:
                    mc = df_tr["Delivery Method"].fillna("Unspecified").value_counts().reset_index()
                    mc.columns = ["Method","Count"]
                    fig = go.Figure(go.Pie(
                        labels=mc["Method"], values=mc["Count"], hole=0.54,
                        marker_colors=BLUE_SCALE[:len(mc)],
                        textinfo="label+percent",
                        hovertemplate="<b>%{label}</b><br>%{value} training(s)<extra></extra>"
                    ))
                    fig.add_annotation(text=f"<b>{len(df_tr)}</b><br>Trainings",
                                       x=0.5, y=0.5, showarrow=False, font_size=14)
                    fig.update_layout(
                        title=dict(text="Training Delivery Breakdown", font_size=13, x=0, font_color="#334155"),
                        **_chart_base(300)
                    )
                    st.markdown('<p class="chart-desc">A healthy mix of delivery methods indicates well-rounded development.</p>', unsafe_allow_html=True)
                    st.plotly_chart(fig, use_container_width=True)

            with col_t2:
                if "Area of Focus" in df_tr.columns:
                    aof = df_tr["Area of Focus"].fillna("General").value_counts().reset_index()
                    aof.columns = ["Area","Count"]
                    fig2 = px.bar(aof, x="Count", y="Area", orientation="h",
                                  color_discrete_sequence=["#2563EB"], text="Count")
                    fig2.update_traces(textposition="outside",
                                       hovertemplate="<b>%{y}</b><br>%{x} training(s)<extra></extra>")
                    fig2.update_layout(
                        title=dict(text="Training Areas of Focus", font_size=13, x=0, font_color="#334155"),
                        xaxis=dict(gridcolor="#F1F5F9", title="Count"),
                        yaxis_title="",
                        **_chart_base(300)
                    )
                    st.markdown('<p class="chart-desc">Identify where training effort is concentrated. Strong profiles cover both technical and soft skill areas.</p>', unsafe_allow_html=True)
                    st.plotly_chart(fig2, use_container_width=True)

            if "Completion Date" in df_tr.columns:
                done = sum(1 for _, r in df_tr.iterrows()
                           if str(r.get("Completion Date","")).strip() not in ["","None","nan"])
                st.markdown(f"**Schedule Completion: {done} of {len(df_tr)} trainings have a date assigned.**")
                st.progress(done/len(df_tr) if len(df_tr) else 0)

            show_cols = [c for c in ["Area of Focus","Training","Delivery Method","Completion Date"] if c in df_tr.columns]
            st.markdown("**Full Training Plan**")
            st.dataframe(df_tr[show_cols], use_container_width=True, hide_index=True)


    # ── TAB 5: PROGRESS & REVIEWS ──
    with tab5:
        col_p1, col_p2 = st.columns(2, gap="medium")

        with col_p1:
            if rev:
                df_rv = pd.DataFrame(rev)
                if "Review Date" in df_rv.columns:
                    df_rv["Review Date"] = pd.to_datetime(df_rv["Review Date"], errors="coerce")
                    df_rv = df_rv.dropna(subset=["Review Date"]).sort_values("Review Date")
                    if not df_rv.empty:
                        df_rv["Review #"] = range(1, len(df_rv)+1)
                        adj_col = df_rv.get("Adjustments Needed", pd.Series([""]*len(df_rv)))
                        df_rv["Flag"] = adj_col.apply(
                            lambda x: "Adjustment Flagged" if str(x).strip() not in ["","None","nan"] else "On Track"
                        )
                        fig = px.scatter(df_rv, x="Review Date", y="Review #",
                                         color="Flag",
                                         color_discrete_map={"On Track":"#059669","Adjustment Flagged":"#F59E0B"},
                                         size=[16]*len(df_rv))
                        fig.add_trace(go.Scatter(
                            x=df_rv["Review Date"], y=df_rv["Review #"],
                            mode="lines", line=dict(color="#E2E8F0", width=1.5),
                            showlegend=False, hoverinfo="skip"
                        ))
                        fig.update_layout(
                            title=dict(text="Review History Timeline", font_size=13, x=0, font_color="#334155"),
                            xaxis=dict(gridcolor="#F1F5F9"),
                            yaxis=dict(gridcolor="#F1F5F9", dtick=1, title="Review #"),
                            **_chart_base(300)
                        )
                        st.markdown('<p class="chart-desc">Each dot is a recorded review. Green = no adjustments. Amber = adjustments were flagged at that session.</p>', unsafe_allow_html=True)
                        st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No progress review records entered yet.")

        with col_p2:
            if mgr:
                df_mgr = pd.DataFrame(mgr)
                if "Status" in df_mgr.columns:
                    mc = df_mgr["Status"].fillna("Unknown").value_counts().reset_index()
                    mc.columns = ["Status","Count"]
                    fig2 = px.bar(mc, x="Status", y="Count", color="Status",
                                  color_discrete_map=STATUS_COLOR, text="Count")
                    fig2.update_traces(textposition="outside", showlegend=False,
                                       hovertemplate="<b>%{x}</b><br>%{y} action(s)<extra></extra>")
                    fig2.update_layout(
                        title=dict(text="Manager Support Action Status", font_size=13, x=0, font_color="#334155"),
                        xaxis_title="",
                        yaxis=dict(gridcolor="#F1F5F9", title="Actions"),
                        **_chart_base(300)
                    )
                    st.markdown('<p class="chart-desc">Tracks follow-through on the manager\'s committed support actions.</p>', unsafe_allow_html=True)
                    st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No manager support data entered yet.")

        # Progress distribution box plot
        all_rows = []
        for section, data, col in [
            ("Performance", perf,  "Progress(%)"),
            ("Short Term",  short, "Progress(%)"),
            ("Long Term",   long,  "Progress(%)"),
            ("Mgr Support", mgr,   "Progress(%)"),
        ]:
            if data:
                df_tmp = pd.DataFrame(data)
                if col in df_tmp.columns:
                    for v in _safe_num(df_tmp[col]):
                        all_rows.append({"Section":section, "Progress":v})

        if all_rows:
            df_ap = pd.DataFrame(all_rows)
            fig3 = px.box(df_ap, x="Section", y="Progress", color="Section",
                          color_discrete_map={"Performance":"#1E40AF","Short Term":"#3B82F6",
                                              "Long Term":"#60A5FA","Mgr Support":"#93C5FD"},
                          points="all")
            fig3.update_layout(
                title=dict(text="Progress Distribution Across All Sections", font_size=13, x=0, font_color="#334155"),
                yaxis=dict(range=[0,105], ticksuffix="%", gridcolor="#F1F5F9", title="Progress %"),
                xaxis_title="", showlegend=False,
                **_chart_base(320)
            )
            st.markdown('<p class="chart-desc" style="margin-top:12px">Each dot is one goal. The box shows the middle 50% of values. A tight cluster near 100% is the ideal outcome.</p>', unsafe_allow_html=True)
            st.plotly_chart(fig3, use_container_width=True)


# ─────────────────────────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────────────────────────

def render_employee_dashboard(user, db_session):

    _inject_css()

    plan = db_session.query(CareerPlan).filter_by(user_id=user.id).first()
    if not plan:
        plan = CareerPlan(user_id=user.id)
        db_session.add(plan)
        db_session.commit()

    # ── TOP NAV ──
    nav1, nav2, nav3, nav4 = st.columns([4, 2, 0.75, 0.75])
    with nav1:
        st.title(f"Career Plan — {user.name}")
        st.caption(
            f"ID: {user.employee_id}  ·  "
            f"{plan.job_title or 'Role Not Set'}  ·  "
            f"{plan.department or 'Department Not Set'}"
        )
    with nav2:
        c_ex, c_pdf = st.columns(2)
        with c_ex:
            excel_data = generate_excel_bytes(user, plan)
            st.download_button("Excel", excel_data,
                f"Plan_{user.employee_id}.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True)
        with c_pdf:
            if PDF_AVAILABLE:
                pdf_data = generate_pdf_report(user, plan)
                st.download_button("PDF", pdf_data,
                    f"Plan_{user.employee_id}.pdf",
                    "application/pdf", use_container_width=True)
            else:
                st.button("PDF", disabled=True, use_container_width=True)
    with nav3:
        if st.button("Refresh", use_container_width=True): st.rerun()
    with nav4:
        if st.button("Logout", type="secondary", use_container_width=True):
            st.session_state.clear(); st.rerun()

    if plan.manager_comments:
        st.info(f"Message from your manager: {plan.manager_comments}")

    st.markdown('<hr class="slim-divider">', unsafe_allow_html=True)

    all_depts = [d.name for d in db_session.query(Department).order_by(Department.name).all()] or ["General"]
    all_mgrs  = [m.name for m in db_session.query(Manager).order_by(Manager.name).all()]       or ["Admin"]

    # ── PROFILE ──
    form_vals = _render_profile(user, plan, db_session, all_depts, all_mgrs)

    st.markdown('<hr class="slim-divider">', unsafe_allow_html=True)

    # ── KPIs ──
    _render_kpis(plan)

    st.markdown('<hr class="slim-divider">', unsafe_allow_html=True)

    # ── ANALYTICS ──
    st.subheader("Performance Overview")
    _render_analytics(plan)

    st.markdown('<hr class="slim-divider">', unsafe_allow_html=True)

    # ── DATA ENTRY ──
    st.subheader("Career Plan Data Entry")

    tabs = st.tabs([
        "Responsibilities","Perf. Goals","Short Term","Long Term",
        "Role Growth","Training","Manager Support","Review",
        "Skill Matrix","Succession"
    ])

    with tabs[0]:
        df_resp = render_table_section("Section 1: Responsibilities","t1",
            ["Responsibility","Q1","Q2","Q3","Q4"], plan.table_responsibilities)
    with tabs[1]:
        df_perf = render_table_section("Section 2: Performance Goals","t2",
            ["Goal","Metric","Target Date","Progress(%)","Status"],
            plan.table_performance_goals,
            config={"Target Date":st.column_config.DateColumn(),
                    "Status":st.column_config.SelectboxColumn(options=["Not Started","In Progress","Completed"]),
                    "Progress(%)":st.column_config.NumberColumn(min_value=0,max_value=100)})
    with tabs[2]:
        df_short = render_table_section("Section 3: Short Term Goals","t3",
            ["Short Term Goals","Action Steps","Progress(%)","Status"],
            plan.table_short_term_goals,
            config={"Status":st.column_config.SelectboxColumn(options=["Pending","Active","Done"]),
                    "Progress(%)":st.column_config.NumberColumn(min_value=0,max_value=100)})
    with tabs[3]:
        df_long = render_table_section("Section 4: Long Term Goals","t4",
            ["Long Term Goals","Action Steps","Progress(%)","Status"],
            plan.table_long_term_goals,
            config={"Status":st.column_config.SelectboxColumn(options=["Pending","Active","Done"]),
                    "Progress(%)":st.column_config.NumberColumn(min_value=0,max_value=100)})
    with tabs[4]:
        df_role = render_table_section("Section 5: Role Growth","t5",
            ["Current Competency","Target Skill","Action Steps","Success Criteria"],
            plan.table_role_growth)
    with tabs[5]:
        df_train = render_table_section("Section 6: Training & Development","t6",
            ["Area of Focus","Training","Delivery Method","Completion Date"],
            plan.table_training,
            config={"Completion Date":st.column_config.DateColumn()})
    with tabs[6]:
        df_mgr = render_table_section("Section 7: Manager Support","t7",
            ["Manager Support","Action plan","Progress(%)","Status"],
            plan.table_manager_support,
            config={"Status":st.column_config.SelectboxColumn(options=["Pending","Active","Done"]),
                    "Progress(%)":st.column_config.NumberColumn(min_value=0,max_value=100)})
    with tabs[7]:
        df_rev = render_table_section("Section 8: Progress Review","t8",
            ["Review Date","Achievements","Adjustments Needed","Next Steps"],
            plan.table_progress_review,
            config={"Review Date":st.column_config.DateColumn()})
    with tabs[8]:
        df_skill = render_table_section("Section 9: Skill Matrix","t9",
            ["Skill","Rating","Expected Rating","How to achieve","End Date"],
            plan.table_skill_matrix,
            config={"End Date":st.column_config.DateColumn(),
                    "Rating":st.column_config.NumberColumn(min_value=0,max_value=5),
                    "Expected Rating":st.column_config.NumberColumn(min_value=0,max_value=5)})
    with tabs[9]:
        df_succ = render_table_section("Section 10: Succession Planning","t10",
            ["Work/Task","Successive mapping"], plan.table_succession_planning)

    st.markdown('<hr class="slim-divider">', unsafe_allow_html=True)

    if st.button("Save All Changes", type="primary", use_container_width=True):
        plan.job_title  = form_vals["new_title"]
        plan.department = form_vals["new_dept"]
        plan.project    = form_vals["new_proj"]
        plan.manager    = form_vals["new_mgr"]
        plan.reviewer   = form_vals["new_rev"]
        plan.team_lead  = form_vals["new_lead"]
        if form_vals["new_start"]:
            plan.start_date = str(form_vals["new_start"])

        plan.table_responsibilities    = df_resp.to_dict("records")
        plan.table_performance_goals   = df_perf.to_dict("records")
        plan.table_short_term_goals    = df_short.to_dict("records")
        plan.table_long_term_goals     = df_long.to_dict("records")
        plan.table_role_growth         = df_role.to_dict("records")
        plan.table_training            = df_train.to_dict("records")
        plan.table_manager_support     = df_mgr.to_dict("records")
        plan.table_progress_review     = df_rev.to_dict("records")
        plan.table_skill_matrix        = df_skill.to_dict("records")
        plan.table_succession_planning = df_succ.to_dict("records")

        def fix_dates(data_list):
            for row in data_list:
                for k, v in row.items():
                    if isinstance(v, (datetime.date, datetime.datetime, pd.Timestamp)):
                        row[k] = str(v).split()[0]
                    try:
                        if pd.isna(v): row[k] = ""
                    except Exception:
                        pass
            return data_list

        plan.table_performance_goals = fix_dates(plan.table_performance_goals)
        plan.table_training          = fix_dates(plan.table_training)
        plan.table_progress_review   = fix_dates(plan.table_progress_review)
        plan.table_skill_matrix      = fix_dates(plan.table_skill_matrix)

        db_session.commit()
        st.toast("All changes saved.")
        time.sleep(0.6)
        st.rerun()