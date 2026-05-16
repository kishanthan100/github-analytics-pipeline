# GitHub Analytics Pipeline
### An Automated Data Engineering Project — From Raw API Data to Live Dashboard

> Ever wondered how a software team is really performing? This project automatically collects activity data from GitHub every day, processes it through a professional data pipeline, and turns it into a clean, interactive dashboard with real insights — fully automated, zero manual work after setup.

---

## The Problem This Solves

When a software team works on GitHub, they generate a huge amount of activity every day:

- Developers push **commits** (code changes)
- They open **pull requests** (proposing changes for review)
- Users and developers open **issues** (bug reports, feature requests)

GitHub shows you this raw data — but it does not tell you what it **means**. It cannot answer questions like:

| Business Question | Why It Matters |
|-------------------|----------------|
| Who are the most active contributors? | Identify key people and potential burnout risks |
| How long does it take to review and merge a PR? | Measure team velocity and bottlenecks |
| Are we resolving issues faster than they are reported? | Know if the backlog is under control |
| Which days is the team most productive? | Plan meetings and releases around peak activity |
| Is the project growing or slowing down over time? | Track momentum of an open source project |

**This project answers all of those questions — automatically, every single day.**

---

##  Project Purpose

This is a complete, production-style **data engineering pipeline** built entirely with free, open source tools.

It collects raw data from the **Apache Airflow** GitHub repository (`apache/airflow`) — one of the most popular open source projects in the world with 16,000+ commits, 8,000+ pull requests, and 10,000+ issues — and transforms it into a live analytics dashboard.

> 💡 Think of it as building your own version of **LinearB** or **Swarmia** — tools that companies pay thousands of dollars per month for — built from scratch for free.

---

##  How The Pipeline Works — Simple Explanation

Imagine a factory with five stations on an assembly line:

```
  🌐              💾               🗄️              🔧              📊
GitHub API  →  Raw JSON Files  →  DuckDB Raw  →  dbt Models  →  Dashboard
  Station 1      Station 2        Station 3       Station 4      Station 5

  Collect        Store            Load            Transform      Display
  raw data       as files         as-is           into insights  to users
```

### What happens at each station:

** Station 1 — Extract (Python)**
A Python script calls the GitHub API three times — once for commits, once for pull requests, once for issues. It saves the responses as JSON files on disk, organized by date. This runs automatically every day.

** Station 2 — Raw Storage (JSON Files)**
The raw JSON files are saved exactly as GitHub sent them — nothing changed, nothing removed. This is your safety net. If anything goes wrong later, you always have the original data to reprocess.

** Station 3 — Load (DuckDB)**
Another Python script reads those JSON files and loads them into DuckDB — a lightweight database that lives as a single file on your computer. At this stage the data is still raw and messy — nested fields, inconsistent formats, no structure.

** Station 4 — Transform (dbt)**
This is where the magic happens. dbt runs SQL models that clean, flatten, and restructure the raw data into a proper **star schema** — the industry standard format for analytics. It creates dimension tables (the "who", "when", "what") and fact tables (the measurable events).

** Station 5 — Dashboard (Streamlit)**
Streamlit reads the clean, structured data from DuckDB and displays it as interactive charts and metrics. Any person — technical or not — can open it in a browser and immediately understand what the data is saying.

---

##  Technology Stack

### Why these specific tools?

| Tool | Role | Why We Use It |
|------|------|---------------|
| **Apache Airflow** | Pipeline Orchestrator | Schedules and monitors the pipeline. If a task fails, it retries automatically and alerts you. Industry standard for data pipelines. |
| **Python** | Scripting | Fetches data from the GitHub API, loads it into DuckDB, and handles file operations. Simple and powerful. |
| **DuckDB** | Analytical Database | A modern database that runs as a single file — no server, no installation, no cost. Extremely fast for analytical queries. Perfect for local development. |
| **dbt Core** | Data Transformation | Transforms raw data using SQL models. Provides version control, testing, and documentation for your data transformations. The industry standard for the "T" in ELT. |
| **Streamlit** | Dashboard | Builds interactive web dashboards with pure Python. No frontend experience needed. Can be deployed publicly for free. |
| **Docker** | Containerization | Packages everything into isolated containers so the project runs identically on any machine — your laptop, a teammate's machine, or a cloud server. |

> ✅ **Every single tool in this stack is 100% free and open source. No cloud account, no credit card, no hidden costs.**

---

##  Data Architecture

This project follows two industry standard architecture patterns:

### 1. Medallion Architecture (Bronze → Silver → Gold)

This is how modern data teams organize their data — in layers, each one cleaner and more refined than the last.

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                   │
│   BRONZE LAYER          SILVER LAYER          GOLD LAYER         │
│   (Raw Data)            (Clean Data)          (Business Data)    │
│                                                                   │
│   Raw JSON files   →    DuckDB raw tables  →  dbt staging    →  dbt marts
│                                                                   │
│   • Exactly as         • Loaded as-is        • Flattened       • Star schema
│     received from      • No changes          • Cleaned         • Ready for
│     GitHub API         • Always preserved    • Standardized      dashboard
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

**Why layers matter:** If there is a bug in the transformation, you can fix it and rerun without re-fetching from the API. The raw data is always safe.

---

### 2. Star Schema (Data Modeling)

The Gold layer is organized as a **star schema** — the most widely used data modeling pattern in analytics.

A star schema has two types of tables:

**Dimension Tables** — the "context" (who, when, what)
**Fact Tables** — the "events" (what happened, how many times)

```
                        ┌──────────────────┐
                        │  dim_contributors │
                        │  ──────────────── │
                        │  contributor_id   │
                        │  author_name      │
                        │  author_email     │
                        │  github_username  │
                        └────────┬─────────┘
                                 │
┌──────────────┐                 │                  ┌─────────────────────┐
│   dim_date   │                 │                  │  fct_pr_cycle_time  │
│  ──────────  │                 ▼                  │  ─────────────────  │
│  date_id     ├──────► fct_daily_activity ◄────────│  pr_id              │
│  year        │        ─────────────────           │  author_username    │
│  month       │        activity_id (PK)            │  opened_date        │
│  day         │        date_id (FK)                │  merged_date        │
│  day_name    │        contributor_id (FK)         │  days_to_merge      │
│  week_number │        activity_type               │  state              │
│  quarter     │        activity_count              └─────────────────────┘
└──────────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │  fct_issue_resolution  │
                    │  ──────────────────── │
                    │  issue_id              │
                    │  author_username       │
                    │  opened_date           │
                    │  closed_date           │
                    │  days_to_resolve       │
                    │  resolution_status     │
                    └────────────────────────┘
```

#### What each table contains:

| Table | Type | Description |
|-------|------|-------------|
| `dim_contributors` | Dimension | Every unique person who has committed code, opened a PR, or filed an issue |
| `dim_date` | Dimension | A row for every date in the dataset with year, month, day, week number, quarter |
| `fct_daily_activity` | Fact | One row per person per day per activity type — how many commits, PRs, issues |
| `fct_pr_cycle_time` | Fact | One row per pull request — how many days it took to review and merge |
| `fct_issue_resolution` | Fact | One row per issue — how many days it took to resolve, whether it is still open |

---

##  Dashboard — 5 Pages Explained

The dashboard has five pages. Here is exactly what each page shows and what insights you can get from it — explained so anyone can understand.

---

###  Page 1 — Overview
**"Give me the big picture in 30 seconds"**

This is the first page you see. It shows the most important numbers at a glance:

- **Total Commits** — how many code changes have been made
- **Total Pull Requests** — how many code reviews have happened, and how many are still waiting
- **Total Issues** — how many bugs/requests exist, and how many are unresolved
- **Total Contributors** — how many unique people have contributed
- **Average days to merge a PR** — the single most important measure of team speed
- **Average days to resolve an issue** — how responsive the team is to bug reports
- **Commit activity line chart** — shows whether the project is growing, steady, or declining over time

>  **Real insight example:** *"The project had 847 commits in the last 3 months with an average PR merge time of 4.2 days. The trend line shows activity is increasing — this is a very healthy, actively maintained project."*

---

###  Page 2 — Contributors
**"Who is doing the work?"**

- **Top contributors by commits** — a horizontal bar chart ranked from most to least active. The longer the bar, the more code that person has written.
- **Top contributors by pull requests** — who opens the most PRs and whose PRs actually get merged
- **Adjustable slider** — choose to see top 5, top 10, or top 20 contributors

>  **Real insight example:** *"The top 3 contributors account for 45% of all commits. This is common in open source — a small core team does most of the work while the community contributes smaller fixes."*

---

###  Page 3 — PR Cycle Time
**"How fast does code get reviewed and shipped?"**

Pull Request cycle time is one of the most important engineering metrics. It measures how long code sits waiting to be reviewed and merged.

- **Summary cards** — average, fastest, and slowest PR merge times
- **Weekly trend line** — is the team getting faster or slower at reviewing code over time?
- **Distribution histogram** — are most PRs merged in 1-2 days, or does it typically take weeks?

>  **Real insight example:** *"PR cycle time jumped from 3 days to 12 days in March. This spike usually means the team was understaffed, dealing with an incident, or had a major release that consumed everyone's attention."*

---

###  Page 4 — Daily Activity
**"When does the team actually do their work?"**

- **Commits by day of week** — a bar chart showing which days have the most activity. Monday? Wednesday? Friday?
- **Activity type breakdown** — a donut chart showing what percentage of all activity is commits vs pull requests vs issues

>  **Real insight example:** *"Tuesday and Wednesday are by far the most active days — 3x more commits than Friday. Smart teams schedule important code reviews mid-week and avoid deploying on Fridays."*

---

###  Page 5 — Issue Trends
**"Is the backlog under control?"**

This page answers one of the most important questions for any project: are we resolving problems faster than new ones are created?

- **Weekly opened vs resolved chart** — if the "opened" line is above "resolved", the backlog is growing. If "resolved" is above "opened", the team is catching up.
- **Resolution time distribution** — how long do issues typically sit open before being resolved?
- **Summary metrics** — total open issues, total resolved, average days to resolve

>  **Real insight example:** *"The team opened 15 issues per week but only resolved 10 — the backlog grew by 5 issues every week for 3 months. Left unchecked, this becomes a serious problem that slows down future development."*

---

##  How to Run This Project

### What you need installed
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Python 3.10+](https://www.python.org/downloads/)
- [Git](https://git-scm.com/)

---

### Step 1 — Get the project
```bash
git clone https://github.com/yourusername/github-analytics.git
cd github-analytics
```

### Step 2 — Configure environment
```bash
# create your config file
echo "GITHUB_REPO=apache/airflow" > .env
```

### Step 3 — Set up dbt (one time only)
```bash
# create isolated Python environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

# install dbt
pip install dbt-duckdb

# create dbt project — choose 'duckdb' when asked
dbt init transform

deactivate
```

### Step 4 — Start everything
```bash
# first time only — set up Airflow database
docker-compose up airflow-init

# start all services
docker-compose up -d airflow-webserver airflow-scheduler streamlit
```

### Step 5 — Open the applications

| Application | URL | Login |
|-------------|-----|-------|
| **Airflow** (pipeline control) | http://localhost:8080 | admin / admin |
| **Dashboard** (analytics) | http://localhost:8501 | no login needed |

### Step 6 — Run the pipeline
1. Open **Airflow** at http://localhost:8080
2. Find the DAG called `github_analytics_pipeline`
3. Click the **▶️ trigger** button to run it now
4. Watch 5 tasks complete one by one:
   ```
   extract_github → load_to_duckdb → dbt_staging → dbt_marts → export_serving_db
   ```
5. Open **Dashboard** at http://localhost:8501 — your data is ready

---

##  Automated Daily Schedule

After the first manual run, the pipeline runs automatically every day:

```
Every day at midnight
        ↓
  extract_github        ← fetch latest commits, PRs, issues from GitHub
        ↓
  load_to_duckdb        ← load raw JSON into DuckDB
        ↓
  dbt_staging           ← clean and flatten the raw data
        ↓
  dbt_marts             ← build star schema tables
        ↓
  export_serving_db     ← update dashboard with fresh data
        ↓
  Dashboard updated ✅   ← open http://localhost:8501
```

No manual work needed after initial setup.

---

## 💡 Key Technical Decisions

### ELT not ETL — why load raw first?
Traditional ETL transforms data before loading it. Modern ELT loads raw data first, then transforms inside the database. This project uses ELT because:
- Raw data is always preserved — if transformation logic has a bug, you fix the model and rerun without re-fetching from the API
- dbt transformations are version controlled, tested, and documented
- DuckDB handles JSON flattening natively and efficiently

### Why separate write and read databases?
DuckDB uses a file lock — only one process can write to it at a time. To prevent Airflow (writing) and Streamlit (reading) from conflicting, the pipeline writes to `github.duckdb` and exports an atomic copy to `github_serving.duckdb` at the very end. Streamlit only ever reads the serving copy.

### Why DuckDB over PostgreSQL or MySQL?
For a project at this scale, DuckDB is faster and simpler. It requires zero setup, runs as a single file, and supports full SQL including complex analytical functions. PostgreSQL would be the right choice when scaling to multiple concurrent users or terabytes of data.

---

## 📈 Future Improvements

- [ ] Add GitHub token support for 5,000 requests/hour (currently 60/hour without token)
- [ ] Add pagination to fetch complete history instead of latest 100 records
- [ ] Add dbt tests for data quality checks on every model
- [ ] Switch SQLite metadata database to PostgreSQL for production Airflow
- [ ] Add SCD Type 2 on `dim_contributors` to track historical changes
- [ ] Deploy dashboard publicly on Streamlit Cloud
- [ ] Replace local JSON files with cloud storage (AWS S3 or MinIO)
- [ ] Add Delta Lake format for ACID transactions and time travel queries
- [ ] Add email/Slack alerts when pipeline fails

---

## 👨 About This Project

This project was built as a portfolio piece demonstrating end-to-end data engineering skills including:

- Pipeline orchestration with Apache Airflow
- REST API data extraction with Python
- ELT architecture and medallion layers
- Data modeling with dbt and star schema design
- Analytical database management with DuckDB
- Dashboard development with Streamlit
- Containerization with Docker

**Built by Kishanthan**
