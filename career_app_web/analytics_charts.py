import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime
import numpy as np


def render_analytics_dashboard(plan, user):
    """
    Full analytics dashboard for admin view of a single employee.
    Call this wherever you want the charts section to appear.
    """

    st.markdown("### 📊 Employee Analytics Overview")
    st.caption("All charts are generated from the employee's career plan data. Charts auto-hide when there's no data to display.")

    # ── Pull all data ──
    perf_data   = plan.table_performance_goals or []
    skills_data = plan.table_skill_matrix or []
    short_data  = plan.table_short_term_goals or []
    long_data   = plan.table_long_term_goals or []
    train_data  = plan.table_training or []
    mgr_data    = plan.table_manager_support or []
    review_data = plan.table_progress_review or []
    resp_data   = plan.table_responsibilities or []

    has_any_data = any([perf_data, skills_data, short_data, long_data, train_data, mgr_data, review_data])

    if not has_any_data:
        st.info("No career plan data has been entered yet. Charts will appear once the employee fills in their plan.")
        return

    # ═══════════════════════════════════════════════════
    # ROW 1 — Goal Health (3 charts)
    # ═══════════════════════════════════════════════════

    st.markdown("#### 🎯 Goal Health")
    st.caption("A snapshot of how the employee's goals are progressing across all sections.")

    col1, col2, col3 = st.columns(3)

    # 1a. PERFORMANCE GOAL STATUS — Donut
    with col1:
        if perf_data:
            df = pd.DataFrame(perf_data)
            if "Status" in df.columns:
                status_counts = df["Status"].fillna("Unknown").value_counts().reset_index()
                status_counts.columns = ["Status", "Count"]

                color_map = {
                    "Completed":    "#059669",
                    "In Progress":  "#2563EB",
                    "Not Started":  "#94A3B8",
                    "Unknown":      "#CBD5E1"
                }
                colors = [color_map.get(s, "#CBD5E1") for s in status_counts["Status"]]

                fig = go.Figure(go.Pie(
                    labels=status_counts["Status"],
                    values=status_counts["Count"],
                    hole=0.55,
                    marker_colors=colors,
                    textinfo="label+percent",
                    hovertemplate="<b>%{label}</b><br>%{value} goals (%{percent})<extra></extra>"
                ))
                fig.add_annotation(text=f"<b>{len(df)}</b><br><span style='font-size:10px'>Goals</span>",
                                   x=0.5, y=0.5, showarrow=False, font_size=14, align="center")
                fig.update_layout(
                    title=dict(text="Performance Goal Status", font_size=13, x=0.02),
                    margin=dict(t=40, b=10, l=10, r=10),
                    height=270,
                    showlegend=True,
                    legend=dict(orientation="h", y=-0.12, font_size=10)
                )
                st.plotly_chart(fig, use_container_width=True)
                st.caption("**What this means:** Shows whether goals are on track. A healthy profile has most goals 'In Progress' or 'Completed' with few 'Not Started'.")
        else:
            st.info("No performance goals data.")

    # 1b. COMBINED GOAL STATUS (short + long) — Grouped Bar
    with col2:
        rows = []
        for row in short_data:
            rows.append({"Type": "Short Term", "Status": row.get("Status", "Unknown")})
        for row in long_data:
            rows.append({"Type": "Long Term", "Status": row.get("Status", "Unknown")})

        if rows:
            df_goals = pd.DataFrame(rows)
            df_grouped = df_goals.groupby(["Type", "Status"]).size().reset_index(name="Count")

            fig = px.bar(
                df_grouped, x="Status", y="Count", color="Type",
                barmode="group",
                color_discrete_map={"Short Term": "#3B82F6", "Long Term": "#1E40AF"},
                text="Count"
            )
            fig.update_traces(textposition="outside", textfont_size=11)
            fig.update_layout(
                title=dict(text="Short vs Long-Term Goal Progress", font_size=13, x=0.02),
                margin=dict(t=40, b=10, l=10, r=10),
                height=270,
                xaxis_title="", yaxis_title="No. of Goals",
                legend=dict(orientation="h", y=-0.18, font_size=10),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            fig.update_yaxes(gridcolor="#F1F5F9", gridwidth=1)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("**What this means:** Compares how many short vs long-term goals are active, pending, or done. Long-term goals typically take more time — this helps spot imbalance.")
        else:
            st.info("No short/long-term goal data.")

    # 1c. AVERAGE PROGRESS % — Horizontal gauge bars
    with col3:
        progress_sections = {}
        if perf_data:
            df_p = pd.DataFrame(perf_data)
            if "Progress(%)" in df_p.columns:
                vals = pd.to_numeric(df_p["Progress(%)"], errors="coerce").dropna()
                if not vals.empty:
                    progress_sections["Perf. Goals"] = round(vals.mean(), 1)

        if short_data:
            df_s = pd.DataFrame(short_data)
            if "Progress(%)" in df_s.columns:
                vals = pd.to_numeric(df_s["Progress(%)"], errors="coerce").dropna()
                if not vals.empty:
                    progress_sections["Short Term"] = round(vals.mean(), 1)

        if long_data:
            df_l = pd.DataFrame(long_data)
            if "Progress(%)" in df_l.columns:
                vals = pd.to_numeric(df_l["Progress(%)"], errors="coerce").dropna()
                if not vals.empty:
                    progress_sections["Long Term"] = round(vals.mean(), 1)

        if mgr_data:
            df_m = pd.DataFrame(mgr_data)
            if "Progress(%)" in df_m.columns:
                vals = pd.to_numeric(df_m["Progress(%)"], errors="coerce").dropna()
                if not vals.empty:
                    progress_sections["Mgr Support"] = round(vals.mean(), 1)

        if progress_sections:
            labels = list(progress_sections.keys())
            values = list(progress_sections.values())
            colors = ["#059669" if v >= 70 else "#2563EB" if v >= 40 else "#F59E0B" for v in values]

            fig = go.Figure()
            for i, (label, val, color) in enumerate(zip(labels, values, colors)):
                fig.add_trace(go.Bar(
                    x=[val], y=[label], orientation="h",
                    marker_color=color,
                    text=f"{val}%", textposition="outside",
                    textfont_size=12,
                    hovertemplate=f"<b>{label}</b>: {val}% avg progress<extra></extra>",
                    showlegend=False,
                    width=0.5
                ))
            fig.update_layout(
                title=dict(text="Average Progress by Section", font_size=13, x=0.02),
                xaxis=dict(range=[0, 115], ticksuffix="%", gridcolor="#F1F5F9"),
                yaxis_title="",
                margin=dict(t=40, b=10, l=10, r=40),
                height=270,
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                barmode="overlay"
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption("**What this means:** Average completion % per plan section. Green = on track (≥70%), Blue = in motion, Amber = needs attention (<40%).")
        else:
            st.info("No progress % data entered.")


    # ═══════════════════════════════════════════════════
    # ROW 2 — Skill Analysis (2 charts)
    # ═══════════════════════════════════════════════════

    if skills_data:
        st.markdown("#### 🧠 Skill Analysis")
        st.caption("Compares the employee's current skill ratings against their expected/target ratings to identify gaps.")

        df_skill = pd.DataFrame(skills_data)
        needed_cols = {"Skill", "Rating", "Expected Rating"}

        col4, col5 = st.columns(2)

        # 2a. SKILL GAP — Grouped Bar (Current vs Expected)
        with col4:
            if needed_cols.issubset(df_skill.columns):
                df_skill["Rating"] = pd.to_numeric(df_skill["Rating"], errors="coerce").fillna(0)
                df_skill["Expected Rating"] = pd.to_numeric(df_skill["Expected Rating"], errors="coerce").fillna(0)

                df_melt = df_skill[["Skill", "Rating", "Expected Rating"]].melt(
                    id_vars="Skill", var_name="Type", value_name="Score"
                )

                fig = px.bar(
                    df_melt, x="Score", y="Skill", color="Type", barmode="group",
                    orientation="h",
                    color_discrete_map={"Rating": "#3B82F6", "Expected Rating": "#1E40AF"},
                    text="Score"
                )
                fig.update_traces(textposition="outside", textfont_size=10)
                fig.update_layout(
                    title=dict(text="Current vs Expected Skill Rating", font_size=13, x=0.02),
                    xaxis=dict(range=[0, 6.5], title="Rating (0–5)", gridcolor="#F1F5F9"),
                    yaxis_title="",
                    margin=dict(t=40, b=10, l=10, r=40),
                    height=max(280, len(df_skill) * 45),
                    legend=dict(orientation="h", y=-0.12, font_size=10),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, use_container_width=True)
                st.caption("**What this means:** Light blue = current skill level. Dark blue = expected/target level. A large gap between them signals where the employee most needs development.")
            else:
                st.info("Skill, Rating and Expected Rating columns required.")

        # 2b. SKILL GAP RADAR — Overlapping polygons
        with col5:
            if needed_cols.issubset(df_skill.columns) and len(df_skill) >= 3:
                df_r = df_skill[["Skill", "Rating", "Expected Rating"]].dropna()

                fig = go.Figure()
                fig.add_trace(go.Scatterpolar(
                    r=df_r["Expected Rating"].tolist() + [df_r["Expected Rating"].iloc[0]],
                    theta=df_r["Skill"].tolist() + [df_r["Skill"].iloc[0]],
                    fill="toself",
                    fillcolor="rgba(30,64,175,0.12)",
                    line=dict(color="#1E40AF", width=2, dash="dash"),
                    name="Expected",
                    hovertemplate="<b>%{theta}</b><br>Expected: %{r}<extra></extra>"
                ))
                fig.add_trace(go.Scatterpolar(
                    r=df_r["Rating"].tolist() + [df_r["Rating"].iloc[0]],
                    theta=df_r["Skill"].tolist() + [df_r["Skill"].iloc[0]],
                    fill="toself",
                    fillcolor="rgba(59,130,246,0.25)",
                    line=dict(color="#3B82F6", width=2.5),
                    name="Current",
                    hovertemplate="<b>%{theta}</b><br>Current: %{r}<extra></extra>"
                ))
                fig.update_layout(
                    polar=dict(
                        radialaxis=dict(visible=True, range=[0, 5], tickfont_size=9, gridcolor="#E2E8F0"),
                        angularaxis=dict(tickfont_size=10)
                    ),
                    title=dict(text="Skill Gap Radar", font_size=13, x=0.02),
                    margin=dict(t=50, b=30, l=30, r=30),
                    height=320,
                    showlegend=True,
                    legend=dict(orientation="h", y=-0.08, font_size=10),
                    paper_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig, use_container_width=True)
                st.caption("**What this means:** The filled blue area = current skills. The dashed outline = expected level. Gaps between them reveal which skills need the most investment.")
            elif needed_cols.issubset(df_skill.columns):
                st.info("At least 3 skills are needed to draw the radar. Use the bar chart on the left.")
            else:
                st.info("Skill, Rating and Expected Rating columns required.")


    # ═══════════════════════════════════════════════════
    # ROW 3 — Timeline & Training (2 charts)
    # ═══════════════════════════════════════════════════

    st.markdown("#### 📅 Timeline & Development")
    st.caption("Tracks when goals are due and how training efforts are distributed.")

    col6, col7 = st.columns(2)

    # 3a. GOAL TIMELINE — Gantt
    with col6:
        gantt_rows = []
        for row in perf_data:
            if row.get("Target Date") and row.get("Goal"):
                gantt_rows.append({
                    "Task": row["Goal"],
                    "Start": str(datetime.date.today()),
                    "Finish": str(row["Target Date"]),
                    "Section": "Performance",
                    "Status": row.get("Status", "Unknown")
                })
        for row in short_data:
            if row.get("Short Term Goals"):
                gantt_rows.append({
                    "Task": row["Short Term Goals"],
                    "Start": str(datetime.date.today()),
                    "Finish": str(datetime.date.today() + datetime.timedelta(days=90)),
                    "Section": "Short Term",
                    "Status": row.get("Status", "Unknown")
                })
        for row in long_data:
            if row.get("Long Term Goals"):
                gantt_rows.append({
                    "Task": row["Long Term Goals"],
                    "Start": str(datetime.date.today()),
                    "Finish": str(datetime.date.today() + datetime.timedelta(days=365)),
                    "Section": "Long Term",
                    "Status": row.get("Status", "Unknown")
                })

        if gantt_rows:
            df_gantt = pd.DataFrame(gantt_rows)
            df_gantt["Start"] = pd.to_datetime(df_gantt["Start"], errors="coerce")
            df_gantt["Finish"] = pd.to_datetime(df_gantt["Finish"], errors="coerce")
            df_gantt = df_gantt.dropna(subset=["Start", "Finish"])
            df_gantt = df_gantt[df_gantt["Finish"] > df_gantt["Start"]]

            if not df_gantt.empty:
                color_map = {
                    "Performance": "#2563EB",
                    "Short Term":  "#3B82F6",
                    "Long Term":   "#1E40AF"
                }
                fig = px.timeline(
                    df_gantt, x_start="Start", x_end="Finish", y="Task",
                    color="Section",
                    color_discrete_map=color_map,
                    hover_data={"Status": True, "Section": True}
                )
                fig.update_yaxes(autorange="reversed")
                fig.update_layout(
                    title=dict(text="Goal Roadmap Timeline", font_size=13, x=0.02),
                    margin=dict(t=40, b=10, l=10, r=10),
                    height=max(280, len(df_gantt) * 32),
                    xaxis_title="",
                    yaxis_title="",
                    legend=dict(orientation="h", y=-0.12, font_size=10),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                fig.update_xaxes(gridcolor="#F1F5F9")
                st.plotly_chart(fig, use_container_width=True)
                st.caption("**What this means:** Each bar represents a goal, from today to its target date. Longer bars = more time given. Short-term goals use a 90-day window; long-term use 1 year.")
            else:
                st.info("No valid date ranges found for timeline.")
        else:
            st.info("No timeline data — add Target Dates to Performance Goals.")

    # 3b. TRAINING — Delivery Method Breakdown + Area of Focus
    with col7:
        if train_data:
            df_train = pd.DataFrame(train_data)

            if "Delivery Method" in df_train.columns:
                method_counts = df_train["Delivery Method"].fillna("Unspecified").value_counts().reset_index()
                method_counts.columns = ["Method", "Count"]

                colors_train = ["#1E40AF", "#2563EB", "#3B82F6", "#60A5FA", "#93C5FD", "#BFDBFE"]

                fig = go.Figure(go.Pie(
                    labels=method_counts["Method"],
                    values=method_counts["Count"],
                    hole=0.5,
                    marker_colors=colors_train[:len(method_counts)],
                    textinfo="label+percent",
                    hovertemplate="<b>%{label}</b><br>%{value} training(s)<extra></extra>"
                ))
                fig.add_annotation(
                    text=f"<b>{len(df_train)}</b><br><span style='font-size:10px'>Trainings</span>",
                    x=0.5, y=0.5, showarrow=False, font_size=14
                )
                fig.update_layout(
                    title=dict(text="Training Delivery Methods", font_size=13, x=0.02),
                    margin=dict(t=40, b=10, l=10, r=10),
                    height=270,
                    legend=dict(orientation="h", y=-0.12, font_size=10),
                    paper_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig, use_container_width=True)
                st.caption("**What this means:** Shows how training is being delivered (e.g., classroom, online, on-the-job). Helps identify if the employee is getting diverse learning modes.")
        else:
            st.info("No training data entered.")


    # ═══════════════════════════════════════════════════
    # ROW 4 — Responsibilities Quarterly Heatmap + Overall Score
    # ═══════════════════════════════════════════════════

    st.markdown("#### 📋 Responsibilities & Overall Readiness")
    st.caption("Shows quarterly workload distribution and a composite readiness score based on all plan data.")

    col8, col9 = st.columns(2)

    # 4a. RESPONSIBILITIES HEATMAP (Q1–Q4 fill rate)
    with col8:
        if resp_data:
            df_resp = pd.DataFrame(resp_data)
            quarters = [q for q in ["Q1", "Q2", "Q3", "Q4"] if q in df_resp.columns]
            if quarters and "Responsibility" in df_resp.columns:
                heat_data = []
                for _, row in df_resp.iterrows():
                    for q in quarters:
                        val = str(row.get(q, "")).strip()
                        heat_data.append({
                            "Responsibility": str(row.get("Responsibility", ""))[:30],
                            "Quarter": q,
                            "Filled": 1 if val and val.lower() not in ["none", "nan", ""] else 0
                        })

                df_heat = pd.DataFrame(heat_data)
                pivot = df_heat.pivot(index="Responsibility", columns="Quarter", values="Filled").fillna(0)

                fig = go.Figure(go.Heatmap(
                    z=pivot.values,
                    x=pivot.columns.tolist(),
                    y=pivot.index.tolist(),
                    colorscale=[[0, "#F1F5F9"], [1, "#1E40AF"]],
                    showscale=False,
                    text=[["✓" if v == 1 else "–" for v in row] for row in pivot.values],
                    texttemplate="%{text}",
                    hovertemplate="<b>%{y}</b><br>%{x}: %{text}<extra></extra>"
                ))
                fig.update_layout(
                    title=dict(text="Responsibilities Quarterly Coverage", font_size=13, x=0.02),
                    margin=dict(t=40, b=10, l=10, r=10),
                    height=max(250, len(pivot) * 38),
                    xaxis_title="",
                    yaxis_title="",
                    paper_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig, use_container_width=True)
                st.caption("**What this means:** Dark blue = responsibility is assigned for that quarter. Light = not yet assigned. Missing quarters highlight planning gaps in workload distribution.")
        else:
            st.info("No responsibilities data.")

    # 4b. OVERALL CAREER READINESS SCORE — Bullet / Composite gauge
    with col9:
        scores = {}

        # Perf goal completion rate
        if perf_data:
            df_p = pd.DataFrame(perf_data)
            if "Status" in df_p.columns:
                completed = (df_p["Status"] == "Completed").sum()
                scores["Goal Completion"] = round((completed / len(df_p)) * 100)
            if "Progress(%)" in df_p.columns:
                vals = pd.to_numeric(df_p["Progress(%)"], errors="coerce").dropna()
                if not vals.empty:
                    scores["Avg Progress"] = round(vals.mean())

        # Skill gap closedness
        if skills_data:
            df_sk = pd.DataFrame(skills_data)
            if {"Rating", "Expected Rating"}.issubset(df_sk.columns):
                df_sk["Rating"] = pd.to_numeric(df_sk["Rating"], errors="coerce").fillna(0)
                df_sk["Expected Rating"] = pd.to_numeric(df_sk["Expected Rating"], errors="coerce").fillna(0)
                gap = df_sk["Expected Rating"] - df_sk["Rating"]
                max_possible_gap = df_sk["Expected Rating"].sum()
                if max_possible_gap > 0:
                    closedness = max(0, round((1 - gap.clip(0).sum() / max_possible_gap) * 100))
                    scores["Skill Gap Closed"] = closedness

        # Training completion
        if train_data:
            df_tr = pd.DataFrame(train_data)
            if "Completion Date" in df_tr.columns:
                filled = df_tr["Completion Date"].apply(lambda x: str(x).strip() not in ["", "None", "nan"]).sum()
                scores["Training Scheduled"] = round((filled / len(df_tr)) * 100)

        # Plan coverage (how many sections have data)
        sections_with_data = sum([
            bool(perf_data), bool(skills_data), bool(short_data), bool(long_data),
            bool(train_data), bool(mgr_data), bool(review_data), bool(resp_data)
        ])
        scores["Plan Coverage"] = round((sections_with_data / 8) * 100)

        if scores:
            labels = list(scores.keys())
            values = list(scores.values())

            bar_colors = ["#059669" if v >= 70 else "#2563EB" if v >= 40 else "#F59E0B" for v in values]
            overall = round(sum(values) / len(values))

            fig = go.Figure()
            for label, val, color in zip(labels, values, bar_colors):
                fig.add_trace(go.Bar(
                    y=[label], x=[val], orientation="h",
                    marker=dict(
                        color=color,
                        line=dict(width=0)
                    ),
                    text=f"{val}%", textposition="outside",
                    textfont_size=11,
                    hovertemplate=f"<b>{label}</b>: {val}%<extra></extra>",
                    showlegend=False,
                    width=0.55
                ))

            # Background reference bars
            fig.add_trace(go.Bar(
                y=labels,
                x=[100] * len(labels),
                orientation="h",
                marker=dict(color="rgba(241,245,249,0.8)"),
                showlegend=False,
                hoverinfo="skip",
                width=0.55
            ))

            fig.update_layout(
                title=dict(text=f"Overall Readiness Score: <b>{overall}%</b>", font_size=13, x=0.02),
                barmode="overlay",
                xaxis=dict(range=[0, 120], ticksuffix="%", gridcolor="#F1F5F9", title=""),
                yaxis_title="",
                margin=dict(t=40, b=10, l=10, r=50),
                height=max(270, len(scores) * 50),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption("**What this means:** A composite view of employee readiness. Green ≥ 70% (strong), Blue 40–69% (progressing), Amber <40% (needs attention). Scores are calculated from live plan data.")
        else:
            st.info("Not enough data to compute readiness score.")


    # ═══════════════════════════════════════════════════
    # ROW 5 — Manager Support + Review Activity
    # ═══════════════════════════════════════════════════

    if mgr_data or review_data:
        st.markdown("#### 🤝 Manager Engagement & Review Activity")
        st.caption("Tracks how actively the manager is engaged in the employee's development plan.")

        col10, col11 = st.columns(2)

        # 5a. MANAGER SUPPORT PLAN status
        with col10:
            if mgr_data:
                df_mgr = pd.DataFrame(mgr_data)
                progress_cols = [c for c in ["Progress(%)", "Status"] if c in df_mgr.columns]

                if "Status" in df_mgr.columns:
                    status_counts = df_mgr["Status"].fillna("Unknown").value_counts().reset_index()
                    status_counts.columns = ["Status", "Count"]

                    fig = px.bar(
                        status_counts, x="Status", y="Count",
                        color="Status",
                        color_discrete_map={
                            "Done": "#059669", "Active": "#2563EB",
                            "Pending": "#F59E0B", "Unknown": "#CBD5E1"
                        },
                        text="Count"
                    )
                    fig.update_traces(textposition="outside", showlegend=False)
                    fig.update_layout(
                        title=dict(text="Manager Support Plan Status", font_size=13, x=0.02),
                        xaxis_title="", yaxis_title="Support Actions",
                        margin=dict(t=40, b=10, l=10, r=10),
                        height=270,
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                    )
                    fig.update_yaxes(gridcolor="#F1F5F9")
                    st.plotly_chart(fig, use_container_width=True)
                    st.caption("**What this means:** Tracks the status of each manager support action. 'Done' actions show follow-through; too many 'Pending' may signal disengagement.")

        # 5b. REVIEW HISTORY activity
        with col11:
            if review_data:
                df_rev = pd.DataFrame(review_data)
                if "Review Date" in df_rev.columns:
                    df_rev["Review Date"] = pd.to_datetime(df_rev["Review Date"], errors="coerce")
                    df_rev = df_rev.dropna(subset=["Review Date"]).sort_values("Review Date")

                    if not df_rev.empty:
                        df_rev["Review #"] = range(1, len(df_rev) + 1)
                        df_rev["Has Adjustments"] = df_rev.get("Adjustments Needed", pd.Series([""] * len(df_rev))).apply(
                            lambda x: "Yes" if str(x).strip() not in ["", "None", "nan"] else "No"
                        )

                        fig = go.Figure()
                        fig.add_trace(go.Scatter(
                            x=df_rev["Review Date"],
                            y=df_rev["Review #"],
                            mode="lines+markers",
                            line=dict(color="#2563EB", width=2),
                            marker=dict(
                                size=12,
                                color=["#059669" if v == "No" else "#F59E0B" for v in df_rev["Has Adjustments"]],
                                line=dict(color="white", width=2)
                            ),
                            hovertemplate="<b>Review #%{y}</b><br>Date: %{x|%b %d, %Y}<extra></extra>"
                        ))
                        fig.update_layout(
                            title=dict(text="Progress Review Timeline", font_size=13, x=0.02),
                            xaxis_title="Date",
                            yaxis_title="Review Count",
                            margin=dict(t=40, b=10, l=10, r=10),
                            height=270,
                            plot_bgcolor="rgba(0,0,0,0)",
                            paper_bgcolor="rgba(0,0,0,0)",
                        )
                        fig.update_xaxes(gridcolor="#F1F5F9")
                        fig.update_yaxes(gridcolor="#F1F5F9", dtick=1)
                        st.plotly_chart(fig, use_container_width=True)
                        st.caption("**What this means:** Each dot is a progress review. Green = review with no adjustments needed (on track). Amber = adjustments were flagged. Gaps between dots mean reviews were skipped.")