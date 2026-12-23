# Study Planner

A personal study workspace built with Python and Streamlit. The application helps students manage academic tasks, deadlines, weekly plans, and study routines.

## Features

- **Overview** — task totals, completion progress, deadline overview, quick task creation, and recent tasks.
- **My tasks** — search, filter, sort, edit, complete, and delete study tasks.
- **Calendar** — monthly deadline view with a selected-day task list and upcoming deadlines.
- **Weekly schedule** — organize planned study sessions across the week.
- **Kanban board** — move tasks between Planned, In Progress, and Completed.
- **Achievements** — track task-related milestones.
- **Study assistant** — view recommended next steps, review the upcoming plan, and use the built-in study guidance chat.
- **Accounts** — register and log in with a separate task space for each account.

Quiz, Quiz History, and Statistics are intentionally hidden from the current interface. Existing database tables and stored records are left untouched.

## Tech stack

- Python
- Streamlit
- PostgreSQL via Supabase
- psycopg
- Pandas and Plotly (available dependencies)

## Run locally

1. Clone the repository:

   ```bash
   git clone https://github.com/zahar6752bit/study-planner.git
   cd study-planner
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create `.streamlit/secrets.toml` locally and add your database connection string:

   ```toml
   DATABASE_URL = "your_supabase_postgresql_connection_string"
   ```

   Do not commit this file or share its contents.

4. Start the application:

   ```bash
   python -m streamlit run app.py
   ```

## Deployment

For Streamlit Community Cloud, add `DATABASE_URL` in the app's **Settings → Secrets**. Keep credentials out of GitHub.

## Project structure

- `app.py` — Streamlit interface, authentication flow, and database operations.
- `ai_assistant.py` — predefined study guidance, recommendations, and quiz data/functions.
- `migrate_sqlite_to_supabase.py` — utility for migrating an existing SQLite database to Supabase.
- `requirements.txt` — Python dependencies.

## Portfolio note

This project demonstrates Python application development, relational database integration, authentication, and user-focused interface design.
