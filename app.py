import streamlit as st
import psycopg
import hashlib
import secrets
import calendar
from datetime import date, timedelta
from ai_assistant import (
    build_study_context,
    generate_assistant_reply
)
st.set_page_config(
    page_title="Study Planner",
    page_icon="S",
    layout="wide"
)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root {
    --app-bg: #F6F7F8;
    --surface: #FFFFFF;
    --surface-soft: #F9FAFB;
    --ink: #18212B;
    --muted: #687482;
    --line: #E5E9ED;
    --accent: #263B36;
    --accent-hover: #1D302B;
    --accent-soft: #EAF0ED;
    --danger: #B54745;
    --warning: #A56B25;
    --success: #34745B;
}
html, body, [class*="css"] {
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--ink);
}
.stApp {
    background: var(--app-bg);
}
[data-testid="stAppViewContainer"] > .main {
    background: var(--app-bg);
}
.block-container {
    max-width: 1440px;
    padding: 2.4rem 3.2rem 3.5rem;
}
h1, h2, h3, h4 {
    font-family: 'Manrope', 'DM Sans', sans-serif;
    color: var(--ink);
    letter-spacing: -0.035em;
}
h1 { font-size: 2.15rem !important; font-weight: 800 !important; margin-bottom: .35rem !important; }
h2 { font-size: 1.55rem !important; font-weight: 700 !important; }
h3 { font-size: 1.15rem !important; font-weight: 700 !important; }
p, label, .stCaption, [data-testid="stMarkdownContainer"] {
    color: var(--ink);
}
[data-testid="stCaptionContainer"], .stCaption {
    color: var(--muted) !important;
}
hr {
    border-color: var(--line) !important;
    margin: 1.4rem 0 !important;
}
/* Sidebar */
[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] > div:first-child {
    padding: 1.25rem .95rem 1.5rem;
}
[data-testid="stSidebar"] h1 {
    font-size: 1.2rem !important;
    letter-spacing: -.04em;
    margin: .2rem 0 .1rem !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: var(--muted);
    font-size: .83rem;
}
[data-testid="stSidebar"] hr {
    margin: 1rem 0 !important;
}
[data-testid="stSidebar"] .stButton {
    margin: .12rem 0;
}
[data-testid="stSidebar"] .stButton > button {
    justify-content: flex-start;
    text-align: left;
    min-height: 2.45rem;
    padding: .48rem .75rem;
    border-radius: 9px;
    background: transparent;
    border: 1px solid transparent;
    color: #53606B;
    font-weight: 600;
    font-size: .88rem;
    box-shadow: none;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: #F3F5F5;
    border-color: #EDF0F0;
    color: var(--ink);
}
[data-testid="stSidebar"] .st-key-logout_button button {
    color: var(--danger);
}
[data-testid="stSidebar"] .st-key-logout_button button:hover {
    background: #FBF1F0;
    border-color: #F2DDDB;
}
/* Buttons and controls */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
    border-radius: 9px;
    min-height: 2.55rem;
    padding: .5rem 1rem;
    font-weight: 600;
    border: 1px solid #DCE2E5;
    background: #FFFFFF;
    color: var(--ink);
    box-shadow: none;
    transition: background .15s ease, border-color .15s ease, transform .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    border-color: #BFCAC7;
    background: #F7F9F8;
    color: var(--ink);
}
.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
}
.stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
    background: var(--accent-hover);
    border-color: var(--accent-hover);
    color: #FFFFFF;
}
input, textarea, [data-baseweb="select"] > div {
    border-radius: 9px !important;
}
[data-baseweb="input"] > div, [data-baseweb="textarea"] > div, [data-baseweb="select"] > div {
    background: #FFFFFF;
    border-color: #DCE2E5;
}
[data-baseweb="input"] > div:focus-within, [data-baseweb="textarea"] > div:focus-within, [data-baseweb="select"] > div:focus-within {
    border-color: #879A93;
    box-shadow: 0 0 0 1px #879A93;
}
/* Calm surfaces instead of repeated heavy cards */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 1rem 1.15rem;
    box-shadow: none;
}
[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: .82rem;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: var(--ink);
    font-family: 'Manrope', sans-serif;
    font-size: 1.8rem;
    font-weight: 700;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: transparent;
    border: 0 !important;
    border-bottom: 1px solid var(--line) !important;
    border-radius: 0;
    padding: .55rem 0;
}
[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 10px;
}
[data-testid="stProgressBar"] > div {
    background: #E7ECE9;
    border-radius: 99px;
}
[data-testid="stProgressBar"] > div > div {
    background: var(--accent);
    border-radius: 99px;
}
[data-testid="stAlert"] {
    border-radius: 10px;
}
[data-testid="stChatMessage"] {
    border: 1px solid var(--line);
    border-radius: 12px;
    background: #FFFFFF;
}
[data-testid="stChatInput"] {
    border-radius: 12px;
}
/* Page hierarchy */
.page-eyebrow {
    color: #6C7C75;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .12em;
    text-transform: uppercase;
    margin-bottom: .45rem;
}
.page-description {
    color: var(--muted);
    font-size: .98rem;
    margin-top: -.1rem;
    margin-bottom: 1.5rem;
}
.section-heading {
    font-family: 'Manrope', sans-serif;
    font-size: 1.08rem;
    font-weight: 700;
    letter-spacing: -.025em;
    margin: .5rem 0 .85rem;
    color: var(--ink);
}
.status-pill {
    display: inline-block;
    border-radius: 99px;
    padding: .22rem .58rem;
    background: var(--accent-soft);
    color: var(--accent);
    font-size: .76rem;
    font-weight: 700;
}
.achievement-mark {
    width: 52px;
    height: 52px;
    display: grid;
    place-items: center;
    border-radius: 14px;
    background: #EAF0ED;
    color: #263B36;
    font: 800 1rem 'Manrope', sans-serif;
    letter-spacing: -.04em;
}
@media (max-width: 900px) {
    .block-container { padding: 1.6rem 1.25rem 2.5rem; }
    h1 { font-size: 1.8rem !important; }
}
@media (max-width: 640px) {
    .block-container { padding: 1.1rem .85rem 2rem; }
    [data-testid="stSidebar"] { min-width: 0; }
    h1 { font-size: 1.55rem !important; }
    [data-testid="stMetricValue"] { font-size: 1.45rem; }
}
</style>
""", unsafe_allow_html=True)
try:
    DATABASE_URL = st.secrets["DATABASE_URL"]
except Exception:
    st.error("DATABASE_URL is missing. Add it to .streamlit/secrets.toml locally or to Streamlit Cloud Secrets.")
    st.stop()
conn = psycopg.connect(DATABASE_URL, sslmode="require")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    username TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    password_salt TEXT NOT NULL,
    created_at TEXT DEFAULT TO_CHAR(CURRENT_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS')
)
""")
cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS users_username_lower_uq ON users (LOWER(username))")
cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task TEXT NOT NULL,
    subject TEXT NOT NULL,
    done INTEGER DEFAULT 0,
    deadline TEXT,
    priority TEXT DEFAULT 'Medium',
    notes TEXT DEFAULT '',
    planned_date TEXT,
    status TEXT DEFAULT 'Planned'
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_results (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subject TEXT NOT NULL,
    topic TEXT NOT NULL,
    correct INTEGER NOT NULL,
    total INTEGER NOT NULL,
    percentage DOUBLE PRECISION NOT NULL,
    completed_at TEXT DEFAULT TO_CHAR(CURRENT_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS')
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS achievements (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    achievement_key TEXT NOT NULL,
    unlocked_at TEXT,
    UNIQUE(user_id, achievement_key)
)
""")
conn.commit()
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 300000
    ).hex()
def clear_account_session():
    for key in list(st.session_state.keys()):
        if key not in ("authenticated", "user_id", "username"):
            del st.session_state[key]
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if not st.session_state.authenticated:
    st.markdown('<div class="page-eyebrow">PERSONAL WORKSPACE</div>', unsafe_allow_html=True)
    st.title("Study Planner")
    st.subheader("A calmer way to stay on top of your studies.")
    login_tab, register_tab = st.tabs(["Log in", "Create account"])
    with login_tab:
        login_username = st.text_input("Username", key="login_username")
        login_password = st.text_input("Password", type="password", key="login_password")
        if st.button("Log in", use_container_width=True):
            cursor.execute(
                "SELECT id, username, password_hash, password_salt FROM users WHERE LOWER(username) = LOWER(%s)",
                (login_username.strip(),)
            )
            account = cursor.fetchone()
            if account and secrets.compare_digest(hash_password(login_password, account[3]), account[2]):
                st.session_state.authenticated = True
                st.session_state.user_id = account[0]
                st.session_state.username = account[1]
                st.session_state.page = "Dashboard"
                st.rerun()
            else:
                st.error("Incorrect username or password.")
    with register_tab:
        new_username = st.text_input("Choose a username", key="register_username")
        new_password = st.text_input("Create a password", type="password", key="register_password")
        confirm_password = st.text_input("Confirm password", type="password", key="confirm_password")
        st.caption("Use at least 8 characters. Do not reuse a password from another account.")
        if st.button("Create account", use_container_width=True):
            clean_username = new_username.strip()
            if len(clean_username) < 3 or len(clean_username) > 30 or not clean_username.replace("_", "").isalnum():
                st.error("Username must be 3–30 characters and contain only letters, numbers, or underscores.")
            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                salt = secrets.token_hex(16)
                try:
                    cursor.execute(
                        "INSERT INTO users (username, password_hash, password_salt) VALUES (%s, %s, %s)",
                        (clean_username, hash_password(new_password, salt), salt)
                    )
                    conn.commit()
                    st.success("Account created. You can now log in.")
                except psycopg.IntegrityError:
                    conn.rollback()
                    st.error("This username is already taken.")
    conn.close()
    st.stop()
USER_ID = st.session_state.user_id
def priority_label(priority):
    value = priority or "Medium"
    return f"{value} priority"
def get_priority_index(priority):
    return {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }.get(priority, 1)
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if st.session_state.page not in {
    "Dashboard", "My Tasks", "Calendar", "Weekly Schedule",
    "Kanban", "Achievements", "AI Assistant"
}:
    st.session_state.page = "Dashboard"
_active_nav_key = {
    "Dashboard": "dashboard",
    "My Tasks": "tasks",
    "Calendar": "calendar",
    "Weekly Schedule": "weekly",
    "Kanban": "kanban",
    "Achievements": "achievements",
    "AI Assistant": "assistant"
}.get(st.session_state.page, "dashboard")
st.markdown(f"""
<style>
[data-testid="stSidebar"] .st-key-nav_{_active_nav_key} button {{
    background: #EAF0ED !important;
    border-color: #E0E9E4 !important;
    color: #263B36 !important;
    font-weight: 700 !important;
}}
</style>
""", unsafe_allow_html=True)
with st.sidebar:
    st.title("Study Planner")
    st.caption("Your personal study assistant")
    st.divider()
    pages = [
        ("Overview", "Dashboard", "dashboard"),
        ("My tasks", "My Tasks", "tasks"),
        ("Calendar", "Calendar", "calendar"),
        ("Weekly schedule", "Weekly Schedule", "weekly"),
        ("Kanban board", "Kanban", "kanban"),
        ("Achievements", "Achievements", "achievements"),
        ("Study assistant", "AI Assistant", "assistant")
    ]
    for label, page_name, nav_key in pages:
        if st.button(label, key=f"nav_{nav_key}", use_container_width=True):
            st.session_state.page = page_name
            st.rerun()
    st.divider()
    st.caption(f"Signed in as **{st.session_state.username}**")
    if st.button("Log out", key="logout_button", use_container_width=True):
        clear_account_session()
        st.session_state.authenticated = False
        st.session_state.pop("user_id", None)
        st.session_state.pop("username", None)
        st.rerun()
    st.caption("Stay organized. Reach your goals!")
cursor.execute("""
    SELECT id, task, subject, done, deadline, priority,
           planned_date, notes, status
    FROM tasks
    WHERE user_id = %s
""", (USER_ID,))
all_tasks = cursor.fetchall()
total = len(all_tasks)
completed = sum(task[3] for task in all_tasks)
active = total - completed
progress = completed / total if total else 0
achievements_list = [
    {
        "key": "first_task",
        "name": "First Step",
        "description": "Create your first task.",
        "icon": "01",
        "condition": total >= 1
    },
    {
        "key": "first_completed",
        "name": "Getting Started",
        "description": "Complete your first task.",
        "icon": "02",
        "condition": completed >= 1
    },
    {
        "key": "ten_completed",
        "name": "Good Progress",
        "description": "Complete 10 tasks.",
        "icon": "03",
        "condition": completed >= 10
    },
    {
        "key": "twenty_tasks",
        "name": "Planner",
        "description": "Create 20 tasks.",
        "icon": "04",
        "condition": total >= 20
    },
    {
        "key": "fifty_completed",
        "name": "Productivity Master",
        "description": "Complete 50 tasks.",
        "icon": "05",
        "condition": completed >= 50
    },
    {
        "key": "hundred_completed",
        "name": "Legend",
        "description": "Complete 100 tasks.",
        "icon": "06",
        "condition": completed >= 100
    }
]
for achievement in achievements_list:
    if achievement["condition"]:
        cursor.execute(
            """
            INSERT INTO achievements
            (user_id, achievement_key, unlocked_at)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id, achievement_key) DO NOTHING
            """,
            (
                USER_ID,
                achievement["key"],
                str(date.today())
            )
        )
conn.commit()
cursor.execute("""
    SELECT achievement_key, unlocked_at
    FROM achievements
    WHERE user_id = %s
""", (USER_ID,))
unlocked_achievements = {
    row[0]: row[1]
    for row in cursor.fetchall()
}
if st.session_state.page == "Dashboard":
    st.markdown("""
        <div style="padding: 10px 0 20px 0;">
            <div class="page-eyebrow">PERSONAL WORKSPACE</div>
            <h1 style="margin: 5px 0;">Welcome back.</h1>
            <p class="page-description">A clear view of your tasks, deadlines and study plan.</p>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("### Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total tasks", total)
    with col2:
        st.metric("Completed", completed, delta=None)
    with col3:
        st.metric("Active", active)
    progress_percent = int(progress * 100)
    st.markdown("""
        <div style="
            background: #FFFFFF;
            padding: 16px 18px;
            border-radius: 12px;
            border: 1px solid #E5E9ED;
            margin: 10px 0 20px 0;
        ">
            <div style="display: flex;
                        justify-content: space-between;
                        margin-bottom: 10px;">
                <span style="color: #53606B;
                             font-weight: 600;">
                    Overall progress
                </span>
                <span style="color: #263B36;
                             font-weight: 700;">
                    """ + str(progress_percent) + """%
                </span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    st.progress(progress)
    st.divider()
    st.markdown("### Deadlines")
    today = date.today()
    tomorrow = today + timedelta(days=1)
    next_week = today + timedelta(days=7)
    overdue_tasks = []
    today_tasks = []
    tomorrow_tasks = []
    upcoming_tasks = []
    for task in all_tasks:
        if task[3] == 1 or not task[4]:
            continue
        try:
            deadline = date.fromisoformat(task[4])
        except ValueError:
            continue
        if deadline < today:
            overdue_tasks.append(task)
        elif deadline == today:
            today_tasks.append(task)
        elif deadline == tomorrow:
            tomorrow_tasks.append(task)
        elif today < deadline <= next_week:
            upcoming_tasks.append(task)
    def show_deadline_tasks(task_list):
        for task in task_list:
            st.markdown(
                f"- **{task[1]}**  \n"
                f"  {task[2]} · {priority_label(task[5])}"
            )
    if overdue_tasks:
        with st.container(border=True):
            st.markdown(
                f"Overdue — {len(overdue_tasks)}**"
            )
            show_deadline_tasks(overdue_tasks)
    if today_tasks:
        with st.container(border=True):
            st.markdown(
                f"Due today — {len(today_tasks)}**"
            )
            show_deadline_tasks(today_tasks)
    if tomorrow_tasks:
        with st.container(border=True):
            st.markdown(
                f"Due tomorrow — {len(tomorrow_tasks)}**"
            )
            show_deadline_tasks(tomorrow_tasks)
    if upcoming_tasks:
        with st.container(border=True):
            st.markdown(
                f"Due within 7 days — {len(upcoming_tasks)}**"
            )
            show_deadline_tasks(upcoming_tasks)
    if not any([
        overdue_tasks,
        today_tasks,
        tomorrow_tasks,
        upcoming_tasks
    ]):
        st.success("No upcoming deadlines. Great work!")
    st.divider()
    st.markdown("### Create a task")
    with st.container(border=True):
        task_name = st.text_input(
            "Task name",
            key="new_task_name"
        )
        subject = st.text_input(
            "Subject",
            key="new_task_subject"
        )
        col1, col2 = st.columns(2)
        with col1:
            deadline = st.date_input(
                "Deadline",
                value=date.today(),
                key="new_task_deadline"
            )
        with col2:
            planned_date = st.date_input(
                "Planned study date",
                value=date.today(),
                key="new_task_planned_date"
            )
        col1, col2 = st.columns(2)
        with col1:
            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"],
                key="new_task_priority"
            )
        with col2:
            notes = st.text_area(
                "Notes",
                placeholder="Add details about this task...",
                key="new_task_notes"
            )
        if st.button(
            "＋ Add task",
            type="primary",
            use_container_width=True
        ):
            if task_name.strip() and subject.strip():
                cursor.execute(
                    """
                    INSERT INTO tasks
                    (user_id, task, subject, deadline, priority,
                     planned_date, notes, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        USER_ID,
                        task_name.strip(),
                        subject.strip(),
                        str(deadline),
                        priority,
                        str(planned_date),
                        notes.strip(),
                        "Planned"
                    )
                )
                conn.commit()
                st.success("Task added successfully!")
                st.rerun()
            else:
                st.warning(
                    "Please enter both task name and subject."
                )
    st.divider()
    st.markdown("### Recent tasks")
    dashboard_search = st.text_input(
        "Search tasks",
        placeholder="Search by task name or subject...",
        key="dashboard_search"
    )
    if dashboard_search:
        search_text = dashboard_search.strip().lower()
        recent_tasks = [
            task for task in all_tasks
            if search_text in task[1].lower()
            or search_text in task[2].lower()
        ]
        st.caption(f"Found {len(recent_tasks)} tasks")
    else:
        recent_tasks = sorted(
            all_tasks,
            key=lambda task: task[0],
            reverse=True
        )[:5]
    if not recent_tasks:
        st.info("No tasks found.")
    else:
        for task in recent_tasks:
            task_id = task[0]
            task_name = task[1]
            subject_name = task[2]
            done = task[3]
            task_deadline = task[4]
            task_priority = task[5]
            planned = task[6]
            task_notes = task[7]
            with st.container(border=True):
                col1, col2, col3 = st.columns([4, 1, 1])
                with col1:
                    st.markdown(f"**{task_name}**")
                    st.caption(f"{subject_name}")
                    st.caption(
                        f"Deadline: {task_deadline or 'Not set'}"
                    )
                    st.caption(
                        f"Planned: {planned or 'Not set'}"
                    )
                    st.caption(priority_label(task_priority))
                    if task_notes:
                        st.caption(f"Notes: {task_notes}")
                with col2:
                    new_status = st.checkbox(
                        "Completed",
                        value=bool(done),
                        key=f"dashboard_task_{task_id}"
                    )
                with col3:
                    delete_task = st.button(
                        "Delete",
                        key=f"dashboard_delete_{task_id}",
                        help="Delete task"
                    )
                if delete_task:
                    cursor.execute(
                        "DELETE FROM tasks WHERE id = %s AND user_id = %s",
                        (task_id, USER_ID)
                    )
                    conn.commit()
                    st.rerun()
                if new_status != bool(done):
                    cursor.execute(
                        """
                        UPDATE tasks
                        SET done = %s,
                            status = %s
                        WHERE id = %s AND user_id = %s
                        """,
                        (
                            int(new_status),
                            "Completed" if new_status else "Planned",
                            task_id,
                            USER_ID
                        )
                    )
                    conn.commit()
                    st.rerun()
    st.divider()
    if st.button(
        "View all tasks →",
        type="primary",
        use_container_width=True
    ):
        st.session_state.page = "My Tasks"
        st.rerun()
elif st.session_state.page == "My Tasks":
    st.markdown('<div class="page-eyebrow">WORKSPACE</div>', unsafe_allow_html=True)
    st.title("My tasks")
    st.markdown('<p class="page-description">Manage priorities, deadlines and planned study sessions.</p>', unsafe_allow_html=True)
    if st.button("Back to overview"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox(
            "Task status",
            ["All tasks", "Active", "Completed"]
        )
    with col2:
        subjects = ["All subjects"] + sorted(
            set(task[2] for task in all_tasks)
        )
        subject_filter = st.selectbox(
            "Filter by subject",
            subjects
        )
    with col3:
        priority_filter = st.selectbox(
            "Filter by priority",
            ["All priorities", "High", "Medium", "Low"]
        )
    search_query = st.text_input(
        "Search tasks",
        placeholder="Enter task name..."
    )
    sort_option = st.selectbox(
        "Sort tasks by",
        [
            "Deadline (nearest first)",
            "Deadline (farthest first)",
            "Task name (A-Z)",
            "Subject (A-Z)",
            "Priority (High to Low)"
        ]
    )
    tasks = list(all_tasks)
    if search_query:
        tasks = [
            task for task in tasks
            if search_query.strip().lower() in task[1].lower()
        ]
    if status_filter == "Active":
        tasks = [task for task in tasks if task[3] == 0]
    elif status_filter == "Completed":
        tasks = [task for task in tasks if task[3] == 1]
    if subject_filter != "All subjects":
        tasks = [
            task for task in tasks
            if task[2] == subject_filter
        ]
    if priority_filter != "All priorities":
        tasks = [
            task for task in tasks
            if task[5] == priority_filter
        ]
    if sort_option == "Deadline (nearest first)":
        tasks.sort(
            key=lambda task: (
                not task[4],
                task[4] or "9999-12-31"
            )
        )
    elif sort_option == "Deadline (farthest first)":
        dated_tasks = [
            task for task in tasks if task[4]
        ]
        undated_tasks = [
            task for task in tasks if not task[4]
        ]
        dated_tasks.sort(
            key=lambda task: task[4],
            reverse=True
        )
        tasks = dated_tasks + undated_tasks
    elif sort_option == "Task name (A-Z)":
        tasks.sort(key=lambda task: task[1].lower())
    elif sort_option == "Subject (A-Z)":
        tasks.sort(key=lambda task: task[2].lower())
    elif sort_option == "Priority (High to Low)":
        tasks.sort(
            key=lambda task: get_priority_index(task[5])
        )
    st.caption(f"Showing {len(tasks)} of {total} tasks")
    st.divider()
    if not tasks:
        st.info("No tasks found.")
    else:
        for task in tasks:
            task_id = task[0]
            task_name = task[1]
            subject_name = task[2]
            done = task[3]
            task_deadline = task[4]
            task_priority = task[5]
            planned = task[6]
            task_notes = task[7]
            with st.container(border=True):
                col1, col2 = st.columns([5, 1])
                with col1:
                    new_status = st.checkbox(
                        task_name,
                        value=bool(done),
                        key=f"task_{task_id}"
                    )
                    st.caption(f"{subject_name}")
                    st.caption(
                        f"Deadline: {task_deadline or 'Not set'}"
                    )
                    st.caption(
                        f"Planned study date: {planned or 'Not set'}"
                    )
                    st.caption(priority_label(task_priority))
                    if task_notes:
                        st.info(f"{task_notes}")
                    if done:
                        st.success("Completed")
                    else:
                        st.warning("In progress")
                with col2:
                    if st.button(
                        "Delete",
                        key=f"delete_{task_id}"
                    ):
                        cursor.execute(
                            "DELETE FROM tasks WHERE id = %s AND user_id = %s",
                            (task_id, USER_ID)
                        )
                        conn.commit()
                        st.rerun()
                if new_status != bool(done):
                    cursor.execute(
                        """
                        UPDATE tasks
                        SET done = %s,
                            status = %s
                        WHERE id = %s AND user_id = %s
                        """,
                        (
                            int(new_status),
                            "Completed" if new_status else "Planned",
                            task_id,
                            USER_ID
                        )
                    )
                    conn.commit()
                    st.rerun()
                with st.expander("Edit task"):
                    try:
                        current_deadline = (
                            date.fromisoformat(task_deadline)
                            if task_deadline
                            else date.today()
                        )
                    except ValueError:
                        current_deadline = date.today()
                    try:
                        current_planned = (
                            date.fromisoformat(planned)
                            if planned
                            else date.today()
                        )
                    except ValueError:
                        current_planned = date.today()
                    priority_options = [
                        "High",
                        "Medium",
                        "Low"
                    ]
                    current_priority = (
                        task_priority
                        if task_priority in priority_options
                        else "Medium"
                    )
                    with st.form(key=f"edit_form_{task_id}"):
                        edited_name = st.text_input(
                            "Task name",
                            value=task_name
                        )
                        edited_subject = st.text_input(
                            "Subject",
                            value=subject_name
                        )
                        edited_deadline = st.date_input(
                            "Deadline",
                            value=current_deadline
                        )
                        edited_planned = st.date_input(
                            "Planned study date",
                            value=current_planned
                        )
                        edited_priority = st.selectbox(
                            "Priority",
                            priority_options,
                            index=priority_options.index(current_priority)
                        )
                        edited_notes = st.text_area(
                            "Notes",
                            value=task_notes or ""
                        )
                        save_changes = st.form_submit_button(
                            "Save changes"
                        )
                        if save_changes:
                            if edited_name.strip() and edited_subject.strip():
                                cursor.execute(
                                    """
                                    UPDATE tasks
                                    SET task = %s,
                                        subject = %s,
                                        deadline = %s,
                                        priority = %s,
                                        planned_date = %s,
                                        notes = %s
                                    WHERE id = %s AND user_id = %s
                                    """,
                                    (
                                        edited_name.strip(),
                                        edited_subject.strip(),
                                        str(edited_deadline),
                                        edited_priority,
                                        str(edited_planned),
                                        edited_notes.strip(),
                                        task_id,
                                        USER_ID
                                    )
                                )
                                conn.commit()
                                st.success("Task updated!")
                                st.rerun()
                            else:
                                st.error(
                                    "Task name and subject cannot be empty."
                                )
elif st.session_state.page == "Calendar":
    st.markdown('<div class="page-eyebrow">PLANNING</div>', unsafe_allow_html=True)
    st.title("Calendar")
    st.markdown('<p class="page-description">See your deadlines across the month and review each day.</p>', unsafe_allow_html=True)
    if st.button("Back to overview"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    if "calendar_month" not in st.session_state:
        today = date.today()
        st.session_state.calendar_month = date(
            today.year,
            today.month,
            1
        )
    if "selected_calendar_date" not in st.session_state:
        st.session_state.selected_calendar_date = date.today()
    current_month = st.session_state.calendar_month
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("Previous"):
            if current_month.month == 1:
                st.session_state.calendar_month = date(
                    current_month.year - 1,
                    12,
                    1
                )
            else:
                st.session_state.calendar_month = date(
                    current_month.year,
                    current_month.month - 1,
                    1
                )
            st.session_state.selected_calendar_date = (
                st.session_state.calendar_month
            )
            st.rerun()
    with col2:
        st.markdown(
            f"<h3 style='text-align: center;'>"
            f"{calendar.month_name[current_month.month]} "
            f"{current_month.year}</h3>",
            unsafe_allow_html=True
        )
    with col3:
        if st.button("Next"):
            if current_month.month == 12:
                st.session_state.calendar_month = date(
                    current_month.year + 1,
                    1,
                    1
                )
            else:
                st.session_state.calendar_month = date(
                    current_month.year,
                    current_month.month + 1,
                    1
                )
            st.session_state.selected_calendar_date = (
                st.session_state.calendar_month
            )
            st.rerun()
    st.divider()
    task_counts = {}
    for task in all_tasks:
        deadline_value = task[4]
        if deadline_value:
            task_counts[deadline_value] = (
                task_counts.get(deadline_value, 0) + 1
            )
    weekdays = [
        "Mon", "Tue", "Wed",
        "Thu", "Fri", "Sat", "Sun"
    ]
    header_cols = st.columns(7)
    for i, weekday in enumerate(weekdays):
        header_cols[i].markdown(f"**{weekday}**")
    month_calendar = calendar.monthcalendar(
        current_month.year,
        current_month.month
    )
    for week in month_calendar:
        day_cols = st.columns(7)
        for i, day in enumerate(week):
            with day_cols[i]:
                if day == 0:
                    st.write(" ")
                else:
                    day_date = date(
                        current_month.year,
                        current_month.month,
                        day
                    )
                    day_string = str(day_date)
                    task_count = task_counts.get(day_string, 0)
                    button_label = (
                        f"{day} · {task_count} "
                        if task_count > 0
                        else str(day)
                    )
                    is_selected = (
                        day_date ==
                        st.session_state.selected_calendar_date
                    )
                    if st.button(
                        button_label,
                        key=f"calendar_day_{day_string}",
                        type="primary" if is_selected else "secondary",
                        use_container_width=True
                    ):
                        st.session_state.selected_calendar_date = day_date
                        st.rerun()
    st.divider()
    selected_date = st.session_state.selected_calendar_date
    st.subheader(
        f"Tasks for {selected_date.strftime('%d %B %Y')}"
    )
    daily_tasks = [
        task for task in all_tasks
        if task[4] == str(selected_date)
    ]
    if not daily_tasks:
        st.info("No tasks scheduled for this date.")
    else:
        for task in daily_tasks:
            with st.container(border=True):
                st.write(f"**{task[1]}**")
                st.caption(f"{task[2]}")
                st.caption(priority_label(task[5]))
                if task[7]:
                    st.caption(f"{task[7]}")
                if task[3]:
                    st.success("Completed")
                else:
                    st.warning("In progress")
    st.divider()
    st.subheader("Upcoming deadlines")
    upcoming_tasks = [
        task for task in all_tasks
        if task[4] and task[4] >= str(date.today())
    ]
    upcoming_tasks.sort(key=lambda task: task[4])
    upcoming_tasks = upcoming_tasks[:10]
    if not upcoming_tasks:
        st.info("No upcoming deadlines.")
    else:
        for task in upcoming_tasks:
            with st.container(border=True):
                st.write(f"**{task[1]}**")
                st.caption(f"{task[2]}")
                st.caption(f"Deadline: {task[4]}")
                st.caption(priority_label(task[5]))
                if task[3]:
                    st.success("Completed")
                else:
                    st.warning("In progress")
elif st.session_state.page == "Weekly Schedule":
    st.markdown('<div class="page-eyebrow">PLANNING</div>', unsafe_allow_html=True)
    st.title("Weekly schedule")
    st.markdown('<p class="page-description">A focused view of what you plan to work on this week.</p>', unsafe_allow_html=True)
    if st.button("Back to overview"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    today = date.today()
    if "schedule_week" not in st.session_state:
        st.session_state.schedule_week = (
            today - timedelta(days=today.weekday())
        )
    week_start = st.session_state.schedule_week
    week_end = week_start + timedelta(days=6)
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("Previous week"):
            st.session_state.schedule_week = (
                week_start - timedelta(days=7)
            )
            st.rerun()
    with col2:
        st.markdown(
            f"<h4 style='text-align:center;'>"
            f"{week_start.strftime('%d %b')} — "
            f"{week_end.strftime('%d %b %Y')}</h4>",
            unsafe_allow_html=True
        )
    with col3:
        if st.button("Next week"):
            st.session_state.schedule_week = (
                week_start + timedelta(days=7)
            )
            st.rerun()
    st.divider()
    day_names = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]
    for day_offset in range(7):
        current_day = week_start + timedelta(days=day_offset)
        day_string = str(current_day)
        day_tasks = [
            task for task in all_tasks
            if task[6] == day_string
        ]
        with st.container(border=True):
            st.subheader(
                f"{day_names[current_day.weekday()]} "
                f"· {current_day.strftime('%d %B')}"
            )
            if current_day == today:
                st.caption("Today")
            if not day_tasks:
                st.caption("No tasks planned.")
            else:
                for task in day_tasks:
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        status_icon = "Completed" if task[3] else "Active"
                        st.write(
                            f"**{task[1]}** · {status_icon}"
                        )
                        st.caption(
                            f"{task[2]} · "
                            f"{priority_label(task[5])}"
                        )
                        if task[4]:
                            st.caption(f"Deadline: {task[4]}")
                        if task[7]:
                            st.caption(f"{task[7]}")
                    with col2:
                        if task[3]:
                            st.success("Done")
                        else:
                            st.warning("Active")
    st.divider()
    weekly_tasks = [
        task for task in all_tasks
        if task[6]
        and week_start <= date.fromisoformat(task[6]) <= week_end
    ]
    weekly_completed = sum(task[3] for task in weekly_tasks)
    weekly_total = len(weekly_tasks)
    st.subheader("Weekly summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Tasks this week", weekly_total)
    col2.metric("Completed", weekly_completed)
    col3.metric("Remaining", weekly_total - weekly_completed)
    weekly_progress = (
        weekly_completed / weekly_total
        if weekly_total else 0
    )
    st.progress(weekly_progress)
    st.caption(
        f"Weekly completion: {int(weekly_progress * 100)}%"
    )
elif st.session_state.page == "Kanban":
    st.markdown('<div class="page-eyebrow">WORKFLOW</div>', unsafe_allow_html=True)
    st.title("Kanban board")
    st.markdown('<p class="page-description">Move each task from planned to in progress and completed.</p>', unsafe_allow_html=True)
    if st.button("Back to overview"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    kanban_columns = st.columns(3)
    kanban_stages = [
        ("Planned", "Planned"),
        ("In progress", "In Progress"),
        ("Completed", "Completed")
    ]
    for column, (column_title, stage) in zip(
        kanban_columns,
        kanban_stages
    ):
        with column:
            st.subheader(column_title)
            stage_tasks = [
                task for task in all_tasks
                if task[8] == stage
            ]
            st.caption(f"{len(stage_tasks)} tasks")
            if not stage_tasks:
                st.info("No tasks here.")
            for task in stage_tasks:
                task_id = task[0]
                task_name = task[1]
                subject = task[2]
                deadline = task[4]
                priority = task[5]
                planned_date = task[6]
                notes = task[7]
                with st.container(border=True):
                    st.write(f"**{task_name}**")
                    st.caption(f"{subject}")
                    st.caption(
                        f"Deadline: {deadline or 'Not set'}"
                    )
                    st.caption(
                        f"Planned: {planned_date or 'Not set'}"
                    )
                    st.caption(priority_label(priority))
                    if notes:
                        with st.expander("Notes"):
                            st.write(notes)
                    st.divider()
                    if stage == "Planned":
                        if st.button(
                            "Start task",
                            key=f"start_{task_id}",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'In Progress',
                                    done = 0
                                WHERE id = %s AND user_id = %s
                                """,
                                (task_id, USER_ID)
                            )
                            conn.commit()
                            st.rerun()
                    elif stage == "In Progress":
                        if st.button(
                            "Move to planned",
                            key=f"back_{task_id}",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'Planned',
                                    done = 0
                                WHERE id = %s AND user_id = %s
                                """,
                                (task_id, USER_ID)
                            )
                            conn.commit()
                            st.rerun()
                        if st.button(
                            "Complete task",
                            key=f"complete_{task_id}",
                            type="primary",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'Completed',
                                    done = 1
                                WHERE id = %s AND user_id = %s
                                """,
                                (task_id, USER_ID)
                            )
                            conn.commit()
                            st.rerun()
                    elif stage == "Completed":
                        if st.button(
                            "Reopen task",
                            key=f"reopen_{task_id}",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'In Progress',
                                    done = 0
                                WHERE id = %s AND user_id = %s
                                """,
                                (task_id, USER_ID)
                            )
                            conn.commit()
                            st.rerun()
    st.divider()
    planned_count = sum(
        1 for task in all_tasks
        if task[8] == "Planned"
    )
    progress_count = sum(
        1 for task in all_tasks
        if task[8] == "In Progress"
    )
    completed_count = sum(
        1 for task in all_tasks
        if task[8] == "Completed"
    )
    st.subheader("Board overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Planned", planned_count)
    col2.metric("In progress", progress_count)
    col3.metric("Completed", completed_count)
elif st.session_state.page == "Achievements":
    st.markdown('<div class="page-eyebrow">MILESTONES</div>', unsafe_allow_html=True)
    st.title("Achievements")
    st.markdown('<p class="page-description">A record of the milestones you have reached.</p>', unsafe_allow_html=True)
    if st.button("Back to overview"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    unlocked_count = len(unlocked_achievements)
    total_achievements = len(achievements_list)
    col1, col2 = st.columns(2)
    col1.metric(
        "Unlocked",
        f"{unlocked_count}/{total_achievements}"
    )
    col2.metric(
        "Remaining",
        total_achievements - unlocked_count
    )
    achievement_progress = (
        unlocked_count / total_achievements
        if total_achievements else 0
    )
    st.progress(achievement_progress)
    st.caption(
        f"Achievement progress: {int(achievement_progress * 100)}%"
    )
    st.divider()
    for achievement in achievements_list:
        is_unlocked = (
            achievement["key"] in unlocked_achievements
        )
        with st.container(border=True):
            col1, col2 = st.columns([1, 5])
            with col1:
                st.markdown(
                    f"<h1>{achievement['icon']}</h1>",
                    unsafe_allow_html=True
                )
            with col2:
                st.subheader(achievement["name"])
                st.write(achievement["description"])
                if is_unlocked:
                    unlocked_date = unlocked_achievements[
                        achievement["key"]
                    ]
                    st.success(
                        f"Unlocked on {unlocked_date}"
                    )
                else:
                    st.caption("Not unlocked yet")
elif st.session_state.page == "AI Assistant":
    st.markdown('<div class="page-eyebrow">SUPPORT</div>', unsafe_allow_html=True)
    st.title("Study assistant")
    st.markdown('<p class="page-description">Get structured guidance based on your current workload.</p>', unsafe_allow_html=True)
    st.divider()
    st.subheader("Recommended next steps")
    active_tasks = [
        task for task in all_tasks
        if task[3] == 0
    ]
    if active_tasks:
        today = date.today()
        def recommendation_score(task):
            deadline = task[4]
            priority = task[5]
            score = 0
            if deadline:
                deadline_date = date.fromisoformat(deadline)
                if deadline_date < today:
                    score += 100
                elif deadline_date == today:
                    score += 80
                elif deadline_date <= today + timedelta(days=2):
                    score += 60
                elif deadline_date <= today + timedelta(days=7):
                    score += 40
            score += get_priority_index(priority) * 10
            return score
        recommended_tasks = sorted(
            active_tasks,
            key=recommendation_score,
            reverse=True
        )
        for task in recommended_tasks[:3]:
            st.info(
                f"**{task[1]}**\n\n"
                f"Subject: {task[2]}\n\n"
                f"Deadline: {task[4] or 'Not set'}\n\n"
                f"Priority: {priority_label(task[5])}"
            )
    else:
        st.success("No active tasks. You are all caught up.")
    st.divider()
    st.subheader("Your upcoming plan")
    today = date.today()
    next_week = today + timedelta(days=6)
    weekly_tasks = [
        task for task in active_tasks
        if task[6]
        and today <= date.fromisoformat(task[6]) <= next_week
    ]
    if weekly_tasks:
        for task in sorted(weekly_tasks, key=lambda x: x[6]):
            st.write(
                f"**{task[6]}** — {task[1]} "
                f"({task[2]})"
            )
    else:
        st.info("No tasks planned for the next 7 days.")
    st.divider()
    st.subheader("Assistant chat")
    modes = [
        "Explain a topic",
        "Create a study plan",
        "Study advice"
    ]
    selected_mode = st.selectbox(
        "Choose assistant mode:",
        modes
    )
    st.caption(
        "Note: This version uses predefined responses, "
        "not a connected AI model."
    )
    study_context = build_study_context(all_tasks)
    with st.expander("My study context"):
        st.write(f"Total tasks: {total}")
        st.write(f"Completed: {completed}")
        st.write(f"Active: {active}")
        st.json(study_context)
    if "assistant_messages" not in st.session_state:
        st.session_state.assistant_messages = []
    for message in st.session_state.assistant_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    user_message = st.chat_input(
        "Ask your study assistant..."
    )
    if user_message:
        st.session_state.assistant_messages.append({
            "role": "user",
            "content": user_message
        })
        assistant_reply = generate_assistant_reply(
            user_message,
            selected_mode,
            all_tasks
        )
        st.session_state.assistant_messages.append({
            "role": "assistant",
            "content": assistant_reply
        })
        st.rerun()
    st.divider()
    st.subheader("Export conversation")
    if st.session_state.assistant_messages:
        chat_text = ""
        for message in st.session_state.assistant_messages:
            role = message["role"].upper()
            chat_text += (
                f"{role}:\n"
                f"{message['content']}\n\n"
            )
        st.download_button(
            label="Download conversation",
            data=chat_text,
            file_name="study_assistant_chat.txt",
            mime="text/plain"
        )
        if st.button("Clear conversation"):
            st.session_state.assistant_messages = []
            st.rerun()
    else:
        st.info("Your chat history is empty.")
conn.close()
