import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="GitHub Analytics",
    page_icon="📊",
    layout="wide",
)

DUCKDB_PATH = "/app/data/duckdb/github_serving.duckdb"


# ─────────────────────────────────────────
# CONNECTION
# ─────────────────────────────────────────
@st.cache_resource
def get_connection():
    return duckdb.connect(DUCKDB_PATH, read_only=True)


@st.cache_data(ttl=3600)
def query(_conn, sql):
    return _conn.execute(sql).df()


conn = get_connection()


# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────
st.sidebar.image(
    "https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png",
    width=60,
)
st.sidebar.title("GitHub Analytics")
st.sidebar.markdown("**Repo:** `apache/airflow`")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Overview",
        "👥 Contributors",
        "⏱️ PR Cycle Time",
        "📅 Daily Activity",
        "🐛 Issue Trends",
    ],
)

st.sidebar.markdown("---")
st.sidebar.caption("Built with Airflow · DuckDB · dbt · Streamlit")


# ─────────────────────────────────────────
# HELPER — metric card row
# ─────────────────────────────────────────
def metric_row(metrics: list):
    cols = st.columns(len(metrics))
    for col, (label, value, delta) in zip(cols, metrics):
        col.metric(label, value, delta)


# ═════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ═════════════════════════════════════════
if page == "🏠 Overview":
    st.title("📊 Repository Overview")
    st.caption("High-level health metrics for apache/airflow")
    st.markdown("---")

    total_commits = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_daily_activity WHERE activity_type = 'commit'")
    total_prs     = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_pr_cycle_time")
    total_issues  = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_issue_resolution")
    contributors  = query(conn, "SELECT COUNT(DISTINCT author_email) as n FROM analytics_staging.stg_commits")
    open_prs      = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_pr_cycle_time WHERE state = 'open'")
    open_issues   = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_issue_resolution WHERE resolution_status = 'open'")
    avg_merge     = query(conn, "SELECT ROUND(AVG(days_to_merge), 1) as n FROM analytics_marts.fct_pr_cycle_time WHERE days_to_merge IS NOT NULL")
    avg_resolve   = query(conn, "SELECT ROUND(AVG(days_to_resolve), 1) as n FROM analytics_marts.fct_issue_resolution WHERE days_to_resolve IS NOT NULL")

    metric_row([
        ("Total Commits",       f"{int(total_commits['n'][0]):,}",  None),
        ("Total Pull Requests", f"{int(total_prs['n'][0]):,}",      f"{int(open_prs['n'][0])} open"),
        ("Total Issues",        f"{int(total_issues['n'][0]):,}",   f"{int(open_issues['n'][0])} open"),
        ("Contributors",        f"{int(contributors['n'][0]):,}",   None),
    ])

    st.markdown("###")

    metric_row([
        ("Avg Days to Merge PR",      f"{avg_merge['n'][0]} days",   None),
        ("Avg Days to Resolve Issue", f"{avg_resolve['n'][0]} days", None),
    ])

    st.markdown("---")

    # Activity over time
    st.subheader("📈 Commit Activity Over Time")
    activity_df = query(conn, """
        SELECT
            activity_date,
            SUM(activity_count) as commits
        FROM analytics_marts.fct_daily_activity
        WHERE activity_type = 'commit'
        GROUP BY activity_date
        ORDER BY activity_date
    """)
    fig = px.line(
        activity_df,
        x="activity_date",
        y="commits",
        title="Daily Commits Over Time",
        labels={"activity_date": "Date", "commits": "Commits"},
        color_discrete_sequence=["#2196F3"],
    )
    fig.update_layout(
        plot_bgcolor="white",
        xaxis=dict(showgrid=True, gridcolor="#f0f0f0"),
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig, use_container_width=True)


# ═════════════════════════════════════════
# PAGE 2 — CONTRIBUTORS
# ═════════════════════════════════════════
elif page == "👥 Contributors":
    st.title("👥 Contributor Analysis")
    st.caption("Who is driving the most activity in the repository")
    st.markdown("---")

    top_n = st.slider("Show top N contributors", 5, 20, 10)

    # Top contributors by commits
    st.subheader("🏆 Top Contributors by Commits")
    commits_df = query(conn, f"""
        SELECT
            author_name,
            SUM(activity_count) as total_commits
        FROM analytics_marts.fct_daily_activity
        JOIN analytics_staging.stg_commits ON identifier = author_email
        WHERE activity_type = 'commit'
        AND author_name IS NOT NULL
        GROUP BY author_name
        ORDER BY total_commits DESC
        LIMIT {top_n}
    """)
    fig = px.bar(
        commits_df,
        x="total_commits",
        y="author_name",
        orientation="h",
        title=f"Top {top_n} Contributors by Commit Count",
        labels={"total_commits": "Commits", "author_name": "Contributor"},
        color="total_commits",
        color_continuous_scale="Blues",
    )
    fig.update_layout(
        yaxis=dict(autorange="reversed"),
        plot_bgcolor="white",
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, use_container_width=True)

    # Top contributors by PRs
    st.subheader("🔀 Top Contributors by Pull Requests")
    pr_df = query(conn, f"""
        SELECT
            author_username,
            COUNT(*) as total_prs,
            COUNT(CASE WHEN state = 'closed' THEN 1 END) as merged_prs
        FROM analytics_marts.fct_pr_cycle_time
        WHERE author_username IS NOT NULL
        GROUP BY author_username
        ORDER BY total_prs DESC
        LIMIT {top_n}
    """)
    fig2 = px.bar(
        pr_df,
        x="author_username",
        y=["total_prs", "merged_prs"],
        title=f"Top {top_n} Contributors by PR Count",
        labels={"value": "Count", "author_username": "Contributor"},
        barmode="group",
        color_discrete_map={"total_prs": "#2196F3", "merged_prs": "#4CAF50"},
    )
    fig2.update_layout(plot_bgcolor="white")
    st.plotly_chart(fig2, use_container_width=True)


# ═════════════════════════════════════════
# PAGE 3 — PR CYCLE TIME
# ═════════════════════════════════════════
elif page == "⏱️ PR Cycle Time":
    st.title("⏱️ Pull Request Cycle Time")
    st.caption("How fast are pull requests being reviewed and merged")
    st.markdown("---")

    avg_df = query(conn, """
        SELECT
            ROUND(AVG(days_to_merge), 1)  as avg_merge,
            ROUND(MIN(days_to_merge), 1)  as min_merge,
            ROUND(MAX(days_to_merge), 1)  as max_merge,
            COUNT(*)                       as total_merged
        FROM analytics_marts.fct_pr_cycle_time
        WHERE days_to_merge IS NOT NULL
    """)

    metric_row([
        ("Avg Days to Merge",  f"{avg_df['avg_merge'][0]} days", None),
        ("Fastest Merge",      f"{avg_df['min_merge'][0]} days", None),
        ("Slowest Merge",      f"{avg_df['max_merge'][0]} days", None),
        ("Total Merged PRs",   f"{int(avg_df['total_merged'][0]):,}", None),
    ])

    st.markdown("---")

    # Weekly avg cycle time
    st.subheader("📉 Weekly Average PR Cycle Time")
    weekly_df = query(conn, """
        SELECT
            DATE_TRUNC('week', opened_date)     as week,
            ROUND(AVG(days_to_merge), 1)        as avg_days
        FROM analytics_marts.fct_pr_cycle_time
        WHERE days_to_merge IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """)
    fig = px.line(
        weekly_df,
        x="week",
        y="avg_days",
        title="Average Days to Merge PR — Weekly Trend",
        labels={"week": "Week", "avg_days": "Avg Days to Merge"},
        color_discrete_sequence=["#FF5722"],
        markers=True,
    )
    fig.update_layout(plot_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

    # Distribution
    st.subheader("📊 PR Cycle Time Distribution")
    dist_df = query(conn, """
        SELECT days_to_merge
        FROM analytics_marts.fct_pr_cycle_time
        WHERE days_to_merge IS NOT NULL
        AND days_to_merge <= 30
    """)
    fig2 = px.histogram(
        dist_df,
        x="days_to_merge",
        nbins=30,
        title="Distribution of Days to Merge (PRs under 30 days)",
        labels={"days_to_merge": "Days to Merge", "count": "Number of PRs"},
        color_discrete_sequence=["#FF5722"],
    )
    fig2.update_layout(plot_bgcolor="white")
    st.plotly_chart(fig2, use_container_width=True)


# ═════════════════════════════════════════
# PAGE 4 — DAILY ACTIVITY
# ═════════════════════════════════════════
elif page == "📅 Daily Activity":
    st.title("📅 Daily Activity Patterns")
    st.caption("When is the team most productive")
    st.markdown("---")

    # Activity by day of week
    st.subheader("📆 Commits by Day of Week")
    dow_df = query(conn, """
        SELECT
            DAYNAME(activity_date)      as day_name,
            DAYOFWEEK(activity_date)    as day_num,
            SUM(activity_count)         as commits
        FROM analytics_marts.fct_daily_activity
        WHERE activity_type = 'commit'
        GROUP BY 1, 2
        ORDER BY day_num
    """)
    fig = px.bar(
        dow_df,
        x="day_name",
        y="commits",
        title="Total Commits by Day of Week",
        labels={"day_name": "Day", "commits": "Commits"},
        color="commits",
        color_continuous_scale="Blues",
    )
    fig.update_layout(
        plot_bgcolor="white",
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, use_container_width=True)

    # Activity type breakdown
    st.subheader("🥧 Activity Breakdown by Type")
    type_df = query(conn, """
        SELECT
            activity_type,
            SUM(activity_count) as total
        FROM analytics_marts.fct_daily_activity
        GROUP BY activity_type
    """)
    fig2 = px.pie(
        type_df,
        names="activity_type",
        values="total",
        title="Activity Split — Commits vs PRs vs Issues",
        color_discrete_sequence=["#2196F3", "#4CAF50", "#FF5722"],
        hole=0.4,
    )
    st.plotly_chart(fig2, use_container_width=True)


# ═════════════════════════════════════════
# PAGE 5 — ISSUE TRENDS
# ═════════════════════════════════════════
elif page == "🐛 Issue Trends":
    st.title("🐛 Issue Trends")
    st.caption("Are issues being resolved or piling up")
    st.markdown("---")

    total    = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_issue_resolution")
    open_i   = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_issue_resolution WHERE resolution_status = 'open'")
    closed_i = query(conn, "SELECT COUNT(*) as n FROM analytics_marts.fct_issue_resolution WHERE resolution_status = 'resolved'")
    avg_res  = query(conn, "SELECT ROUND(AVG(days_to_resolve), 1) as n FROM analytics_marts.fct_issue_resolution WHERE days_to_resolve IS NOT NULL")

    metric_row([
        ("Total Issues",          f"{int(total['n'][0]):,}",   None),
        ("Open Issues",           f"{int(open_i['n'][0]):,}",  None),
        ("Resolved Issues",       f"{int(closed_i['n'][0]):,}", None),
        ("Avg Days to Resolve",   f"{avg_res['n'][0]} days",   None),
    ])

    st.markdown("---")

    # Weekly opened vs closed
    st.subheader("📈 Weekly Issues Opened vs Resolved")
    weekly_df = query(conn, """
        SELECT
            DATE_TRUNC('week', opened_date)     as week,
            COUNT(*)                            as opened,
            COUNT(CASE WHEN resolution_status = 'resolved'
                  THEN 1 END)                   as resolved
        FROM analytics_marts.fct_issue_resolution
        GROUP BY 1
        ORDER BY 1
    """)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=weekly_df["week"], y=weekly_df["opened"],
        name="Opened", line=dict(color="#FF5722"), fill="tozeroy",
    ))
    fig.add_trace(go.Scatter(
        x=weekly_df["week"], y=weekly_df["resolved"],
        name="Resolved", line=dict(color="#4CAF50"), fill="tozeroy",
    ))
    fig.update_layout(
        title="Issues Opened vs Resolved Per Week",
        plot_bgcolor="white",
        xaxis_title="Week",
        yaxis_title="Issue Count",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Resolution time distribution
    st.subheader("📊 Issue Resolution Time Distribution")
    res_df = query(conn, """
        SELECT days_to_resolve
        FROM analytics_marts.fct_issue_resolution
        WHERE days_to_resolve IS NOT NULL
        AND days_to_resolve <= 60
    """)
    fig2 = px.histogram(
        res_df,
        x="days_to_resolve",
        nbins=30,
        title="Distribution of Days to Resolve Issues (under 60 days)",
        labels={"days_to_resolve": "Days to Resolve", "count": "Issues"},
        color_discrete_sequence=["#4CAF50"],
    )
    fig2.update_layout(plot_bgcolor="white")
    st.plotly_chart(fig2, use_container_width=True)