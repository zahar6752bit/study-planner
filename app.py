import streamlit as st
import sqlite3
import calendar
from datetime import date, timedelta
from collections import Counter
from ai_assistant import (
    build_study_context,
    get_active_tasks,
    get_smart_recommendations,
    get_personalized_study_plan,
    generate_assistant_reply,
    export_chat_history,
    get_quiz_subjects,
    get_quiz_topics,
    generate_quiz,
    check_quiz_answers
)
# PAGE SETTINGS
st.set_page_config(
    page_title="Study Planner",
    page_icon="📚",
    layout="wide"
)
st.markdown("""
<style>
/* Main background */
.stApp {
    background-color: #F7F5FB;
}
/* Main headings */
h1, h2, h3 {
    color: #30243D;
}
/* Buttons */
.stButton > button {
    background-color: #8052B8;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 8px 18px;
}
/* Cards */
div[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #EAE4F2;
}
</style>
""", unsafe_allow_html=True)
# DATABASE
conn = sqlite3.connect("study_planner.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    subject TEXT NOT NULL,
    done INTEGER DEFAULT 0
)
""")
cursor.execute("PRAGMA table_info(tasks)")
columns = [column[1] for column in cursor.fetchall()]
if "deadline" not in columns:
    cursor.execute("ALTER TABLE tasks ADD COLUMN deadline TEXT")
if "priority" not in columns:
    cursor.execute(
        "ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'Medium'"
    )
if "notes" not in columns:
    cursor.execute(
        "ALTER TABLE tasks ADD COLUMN notes TEXT DEFAULT ''"
    )
if "planned_date" not in columns:
    cursor.execute(
        "ALTER TABLE tasks ADD COLUMN planned_date TEXT"
    )
if "status" not in columns:
    cursor.execute(
        "ALTER TABLE tasks ADD COLUMN status TEXT DEFAULT 'Planned'"
    )
# QUIZ RESULTS DATABASE
cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT NOT NULL,
    topic TEXT NOT NULL,
    correct INTEGER NOT NULL,
    total INTEGER NOT NULL,
    percentage REAL NOT NULL,
    completed_at TEXT DEFAULT (datetime('now', 'localtime'))
)
""")
conn.commit()
# SYNCHRONIZE OLD TASKS
cursor.execute("""
    UPDATE tasks
    SET status = 'Completed'
    WHERE done = 1
""")
cursor.execute("""
    UPDATE tasks
    SET status = 'Planned'
    WHERE status IS NULL OR status = ''
""")
cursor.execute("""
    UPDATE tasks
    SET done = 1
    WHERE status = 'Completed'
""")
conn.commit()
# ACHIEVEMENTS DATABASE
cursor.execute("""
CREATE TABLE IF NOT EXISTS achievements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    achievement_key TEXT UNIQUE,
    unlocked_at TEXT
)
""")
conn.commit()
# HELPER FUNCTIONS
def priority_label(priority):
    icons = {
        "High": "🔴",
        "Medium": "🟡",
        "Low": "🟢"
    }
    return f"{icons.get(priority, '⚪')} {priority or 'Medium'}"
def get_priority_index(priority):
    return {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }.get(priority, 1)
    message = message.strip()
    if mode == "Explain a topic":
        return (
            f"📘 Let's understand: {message}\n\n"
            "1. Start with the basic definition.\n"
            "2. Identify the main ideas.\n"
            "3. Find a simple example.\n"
            "4. Try explaining the topic in your own words.\n\n"
            "Tip: Divide a difficult topic into smaller parts."
        )
    elif mode == "Create a study plan":
        active_tasks = [task for task in tasks if task[3] == 0]
        if not active_tasks:
            return "You have no active tasks. Add some tasks first!"
        result = "🗓️ Your study plan:\n\n"
        for i, task in enumerate(active_tasks[:5], start=1):
            result += (
                f"{i}. {task[1]} — {task[2]}\n"
                f"   Priority: {task[5] or 'Medium'}\n\n"
            )
        result += "Start with the most important task."
        return result
    elif mode == "Create a quiz":
        return (
            f"🧠 Quiz preparation: {message}\n\n"
            "Try answering these questions:\n"
            "1. What are the main concepts of this topic?\n"
            "2. Can you explain it in your own words?\n"
            "3. Give one practical example.\n"
            "4. What is the most difficult part?\n\n"
            "These are practice prompts, not AI-generated questions."
        )
    elif mode == "Study advice":
        return (
            "💡 Study tips:\n\n"
            "1. Choose one task to focus on.\n"
            "2. Divide it into smaller steps.\n"
            "3. Remove distractions.\n"
            "4. Take short breaks.\n"
            "5. Review what you learned at the end.\n\n"
            "Consistency is more important than trying to do "
            "everything at once."
        )
    return "Choose a study mode to get started."
    context = []
    for task in tasks:
        context.append({
            "task": task[1],
            "subject": task[2],
            "completed": bool(task[3]),
            "deadline": task[4] or "Not set",
            "priority": task[5] or "Medium",
            "planned_date": task[6] or "Not set",
            "status": task[8] or "Planned"
        })
    return context
# NAVIGATION
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
with st.sidebar:
    st.title("📚 Study Planner")
    st.caption("Your personal study assistant")
    st.divider()
    pages = [
        ("🏠 Dashboard", "Dashboard"),
        ("📝 My Tasks", "My Tasks"),
        ("📅 Calendar", "Calendar"),
        ("📊 Statistics", "Statistics"),
        ("🗓️ Weekly Schedule", "Weekly Schedule"),
        ("📌 Kanban Board", "Kanban"),
        ("🏆 Achievements", "Achievements"),
	("🤖 AI Study Assistant", "AI Assistant"),
	("📝 Quiz", "Quiz"),
	("Quiz History", "Quiz History")
    ]
    for label, page_name in pages:
        if st.button(label, use_container_width=True):
            st.session_state.page = page_name
            st.rerun()
    st.divider()
    st.caption("Stay organized. Reach your goals!")
# GET TASKS
cursor.execute("""
    SELECT id, task, subject, done, deadline, priority,
           planned_date, notes, status
    FROM tasks
""")
all_tasks = cursor.fetchall()
total = len(all_tasks)
completed = sum(task[3] for task in all_tasks)
active = total - completed
progress = completed / total if total else 0
# ACHIEVEMENTS SYSTEM
achievements_list = [
    {
        "key": "first_task",
        "name": "First Step",
        "description": "Create your first task.",
        "icon": "🌱",
        "condition": total >= 1
    },
    {
        "key": "first_completed",
        "name": "Getting Started",
        "description": "Complete your first task.",
        "icon": "⭐",
        "condition": completed >= 1
    },
    {
        "key": "ten_completed",
        "name": "Good Progress",
        "description": "Complete 10 tasks.",
        "icon": "🔥",
        "condition": completed >= 10
    },
    {
        "key": "twenty_tasks",
        "name": "Planner",
        "description": "Create 20 tasks.",
        "icon": "📚",
        "condition": total >= 20
    },
    {
        "key": "fifty_completed",
        "name": "Productivity Master",
        "description": "Complete 50 tasks.",
        "icon": "🏆",
        "condition": completed >= 50
    },
    {
        "key": "hundred_completed",
        "name": "Legend",
        "description": "Complete 100 tasks.",
        "icon": "👑",
        "condition": completed >= 100
    }
]
for achievement in achievements_list:
    if achievement["condition"]:
        cursor.execute(
            """
            INSERT OR IGNORE INTO achievements
            (achievement_key, unlocked_at)
            VALUES (?, ?)
            """,
            (
                achievement["key"],
                str(date.today())
            )
        )
conn.commit()
cursor.execute("""
    SELECT achievement_key, unlocked_at
    FROM achievements
""")
unlocked_achievements = {
    row[0]: row[1]
    for row in cursor.fetchall()
}
# DASHBOARD
if st.session_state.page == "Dashboard":
    # HEADER
    st.markdown("""
        <div style="padding: 10px 0 20px 0;">
            <div style="color: #8B70B5; font-size: 13px;
                        font-weight: 600; letter-spacing: 1px;">
                YOUR PERSONAL WORKSPACE
            </div>
            <h1 style="margin: 5px 0; color: #30243D;">
                Welcome back!
            </h1>
            <p style="color: #81768E; font-size: 16px;">
                Let's make today productive.
            </p>
        </div>
    """, unsafe_allow_html=True)
    # PROGRESS
    st.markdown("### Your overview")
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
            padding: 20px;
            border-radius: 14px;
            border: 1px solid #EAE4F2;
            margin: 10px 0 20px 0;
        ">
            <div style="display: flex;
                        justify-content: space-between;
                        margin-bottom: 10px;">
                <span style="color: #51445F;
                             font-weight: 600;">
                    Overall progress
                </span>
                <span style="color: #8052B8;
                             font-weight: 700;">
                    """ + str(progress_percent) + """%
                </span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    st.progress(progress)
    # DEADLINE NOTIFICATIONS
    st.divider()
    st.markdown("### Deadline overview")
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
                f"🔴 **Overdue — {len(overdue_tasks)}**"
            )
            show_deadline_tasks(overdue_tasks)
    if today_tasks:
        with st.container(border=True):
            st.markdown(
                f"🟠 **Due today — {len(today_tasks)}**"
            )
            show_deadline_tasks(today_tasks)
    if tomorrow_tasks:
        with st.container(border=True):
            st.markdown(
                f"🔵 **Due tomorrow — {len(tomorrow_tasks)}**"
            )
            show_deadline_tasks(tomorrow_tasks)
    if upcoming_tasks:
        with st.container(border=True):
            st.markdown(
                f"🟣 **Due within 7 days — {len(upcoming_tasks)}**"
            )
            show_deadline_tasks(upcoming_tasks)
    if not any([
        overdue_tasks,
        today_tasks,
        tomorrow_tasks,
        upcoming_tasks
    ]):
        st.success("No upcoming deadlines. Great work!")
    # ADD TASK
    st.divider()
    st.markdown("### Create a new task")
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
                    (task, subject, deadline, priority,
                     planned_date, notes, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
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
    # RECENT TASKS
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
                        "🗑️",
                        key=f"dashboard_delete_{task_id}",
                        help="Delete task"
                    )
                if delete_task:
                    cursor.execute(
                        "DELETE FROM tasks WHERE id = ?",
                        (task_id,)
                    )
                    conn.commit()
                    st.rerun()
                if new_status != bool(done):
                    cursor.execute(
                        """
                        UPDATE tasks
                        SET done = ?,
                            status = ?
                        WHERE id = ?
                        """,
                        (
                            int(new_status),
                            "Completed" if new_status else "Planned",
                            task_id
                        )
                    )
                    conn.commit()
                    st.rerun()
    # VIEW ALL TASKS
    st.divider()
    if st.button(
        "View all tasks →",
        type="primary",
        use_container_width=True
    ):
        st.session_state.page = "My Tasks"
        st.rerun()
# MY TASKS
elif st.session_state.page == "My Tasks":
    st.title("📝 My Tasks")
    st.write("Manage and organize all your study tasks.")
    if st.button("← Back to Dashboard"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    # FILTERS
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
    # SEARCH
    search_query = st.text_input(
        "🔎 Search tasks",
        placeholder="Enter task name..."
    )
    # SORTING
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
    # FILTERING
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
    # SORTING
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
    # DISPLAY TASKS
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
                    st.caption(f"📚 {subject_name}")
                    st.caption(
                        f"📅 Deadline: {task_deadline or 'Not set'}"
                    )
                    st.caption(
                        f"🗓️ Planned study date: {planned or 'Not set'}"
                    )
                    st.caption(priority_label(task_priority))
                    if task_notes:
                        st.info(f"🗒️ {task_notes}")
                    if done:
                        st.success("Completed")
                    else:
                        st.warning("In progress")
                with col2:
                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{task_id}"
                    ):
                        cursor.execute(
                            "DELETE FROM tasks WHERE id = ?",
                            (task_id,)
                        )
                        conn.commit()
                        st.rerun()
                # UPDATE COMPLETION STATUS
                if new_status != bool(done):
                    cursor.execute(
                        """
                        UPDATE tasks
                        SET done = ?,
                            status = ?
                        WHERE id = ?
                        """,
                        (
                            int(new_status),
                            "Completed" if new_status else "Planned",
                            task_id
                        )
                    )
                    conn.commit()
                    st.rerun()
                # EDIT TASK
                with st.expander("✏️ Edit task"):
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
                            "🗒️ Notes",
                            value=task_notes or ""
                        )
                        save_changes = st.form_submit_button(
                            "💾 Save changes"
                        )
                        if save_changes:
                            if edited_name.strip() and edited_subject.strip():
                                cursor.execute(
                                    """
                                    UPDATE tasks
                                    SET task = ?,
                                        subject = ?,
                                        deadline = ?,
                                        priority = ?,
                                        planned_date = ?,
                                        notes = ?
                                    WHERE id = ?
                                    """,
                                    (
                                        edited_name.strip(),
                                        edited_subject.strip(),
                                        str(edited_deadline),
                                        edited_priority,
                                        str(edited_planned),
                                        edited_notes.strip(),
                                        task_id
                                    )
                                )
                                conn.commit()
                                st.success("Task updated!")
                                st.rerun()
                            else:
                                st.error(
                                    "Task name and subject cannot be empty."
                                )
# CALENDAR
elif st.session_state.page == "Calendar":
    st.title("📅 Calendar")
    st.write("Plan your study tasks by month.")
    if st.button("← Back to Dashboard"):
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
    # MONTH NAVIGATION
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("⬅ Previous"):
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
        if st.button("Next ➡"):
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
    # COUNT TASKS FOR EACH DEADLINE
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
                        f"{day} · {task_count} 📌"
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
    # SELECTED DATE TASKS
    selected_date = st.session_state.selected_calendar_date
    st.subheader(
        f"📌 Tasks for {selected_date.strftime('%d %B %Y')}"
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
                st.caption(f"📚 {task[2]}")
                st.caption(priority_label(task[5]))
                if task[7]:
                    st.caption(f"🗒️ {task[7]}")
                if task[3]:
                    st.success("Completed")
                else:
                    st.warning("In progress")
    st.divider()
    # UPCOMING DEADLINES
    st.subheader("⏳ Upcoming deadlines")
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
                st.caption(f"📚 {task[2]}")
                st.caption(f"📅 Deadline: {task[4]}")
                st.caption(priority_label(task[5]))
                if task[3]:
                    st.success("Completed")
                else:
                    st.warning("In progress")
# STATISTICS
elif st.session_state.page == "Statistics":
    st.title("📊 Statistics")
    st.write("Track your study progress and task completion.")
    if st.button("← Back to Dashboard"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    # MAIN METRICS
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📋 Total tasks", total)
    col2.metric("✅ Completed", completed)
    col3.metric("⏳ Active", active)
    col4.metric("📈 Completion", f"{int(progress * 100)}%")
    st.subheader("Overall progress")
    st.progress(progress)
    st.divider()
    # COMPLETION CHART
    st.subheader("📌 Completed vs Active")
    if total > 0:
        st.bar_chart({
            "Tasks": {
                "Completed": completed,
                "Active": active
            }
        })
    else:
        st.info("Add tasks to see your statistics.")
    st.divider()
    # SUBJECT STATISTICS
    st.subheader("📚 Tasks by subject")
    subject_counts = Counter(
        task[2] for task in all_tasks
    )
    if subject_counts:
        st.bar_chart(dict(subject_counts))
    else:
        st.info("No subject data available.")
    st.divider()
    # PRIORITY STATISTICS
    st.subheader("🎯 Tasks by priority")
    priority_counts = Counter(
        task[5] or "Medium" for task in all_tasks
    )
    priority_data = {
        "High": priority_counts.get("High", 0),
        "Medium": priority_counts.get("Medium", 0),
        "Low": priority_counts.get("Low", 0)
    }
    st.bar_chart(priority_data)
    st.divider()
    # TASK STATUS DETAILS
    st.subheader("📋 Detailed overview")
    if total:
        st.write(f"**Total tasks:** {total}")
        st.write(f"**Completed tasks:** {completed}")
        st.write(f"**Active tasks:** {active}")
        st.write(f"**Completion rate:** {int(progress * 100)}%")
    else:
        st.info("You haven't added any tasks yet.")
# WEEKLY SCHEDULE
elif st.session_state.page == "Weekly Schedule":
    st.title("🗓️ Weekly Schedule")
    st.write("Organize your study tasks throughout the week.")
    if st.button("← Back to Dashboard"):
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
    # WEEK NAVIGATION
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        if st.button("⬅ Previous week"):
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
        if st.button("Next week ➡"):
            st.session_state.schedule_week = (
                week_start + timedelta(days=7)
            )
            st.rerun()
    st.divider()
    # WEEKLY TASKS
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
                st.caption("📍 Today")
            if not day_tasks:
                st.caption("No tasks planned.")
            else:
                for task in day_tasks:
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        status_icon = "✅" if task[3] else "⏳"
                        st.write(
                            f"{status_icon} **{task[1]}**"
                        )
                        st.caption(
                            f"📚 {task[2]} · "
                            f"{priority_label(task[5])}"
                        )
                        if task[4]:
                            st.caption(f"Deadline: {task[4]}")
                        if task[7]:
                            st.caption(f"🗒️ {task[7]}")
                    with col2:
                        if task[3]:
                            st.success("Done")
                        else:
                            st.warning("Active")
    st.divider()
    # WEEK SUMMARY
    weekly_tasks = [
        task for task in all_tasks
        if task[6]
        and week_start <= date.fromisoformat(task[6]) <= week_end
    ]
    weekly_completed = sum(task[3] for task in weekly_tasks)
    weekly_total = len(weekly_tasks)
    st.subheader("📊 Weekly summary")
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
# KANBAN BOARD
elif st.session_state.page == "Kanban":
    st.title("📌 Kanban Board")
    st.write("Organize your tasks by their current status.")
    if st.button("← Back to Dashboard"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    # KANBAN COLUMNS
    kanban_columns = st.columns(3)
    kanban_stages = [
        ("📋 Planned", "Planned"),
        ("🔄 In Progress", "In Progress"),
        ("✅ Completed", "Completed")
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
                    st.caption(f"📚 {subject}")
                    st.caption(
                        f"📅 Deadline: {deadline or 'Not set'}"
                    )
                    st.caption(
                        f"🗓️ Planned: {planned_date or 'Not set'}"
                    )
                    st.caption(priority_label(priority))
                    if notes:
                        with st.expander("🗒️ Notes"):
                            st.write(notes)
                    st.divider()
                    # PLANNED TASK
                    if stage == "Planned":
                        if st.button(
                            "➡ Start task",
                            key=f"start_{task_id}",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'In Progress',
                                    done = 0
                                WHERE id = ?
                                """,
                                (task_id,)
                            )
                            conn.commit()
                            st.rerun()
                    # IN PROGRESS TASK
                    elif stage == "In Progress":
                        if st.button(
                            "⬅ Back to Planned",
                            key=f"back_{task_id}",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'Planned',
                                    done = 0
                                WHERE id = ?
                                """,
                                (task_id,)
                            )
                            conn.commit()
                            st.rerun()
                        if st.button(
                            "Complete task ✅",
                            key=f"complete_{task_id}",
                            type="primary",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'Completed',
                                    done = 1
                                WHERE id = ?
                                """,
                                (task_id,)
                            )
                            conn.commit()
                            st.rerun()
                    # COMPLETED TASK
                    elif stage == "Completed":
                        if st.button(
                            "↩ Reopen task",
                            key=f"reopen_{task_id}",
                            use_container_width=True
                        ):
                            cursor.execute(
                                """
                                UPDATE tasks
                                SET status = 'In Progress',
                                    done = 0
                                WHERE id = ?
                                """,
                                (task_id,)
                            )
                            conn.commit()
                            st.rerun()
    st.divider()
    # BOARD OVERVIEW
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
    st.subheader("📊 Board Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("📋 Planned", planned_count)
    col2.metric("🔄 In Progress", progress_count)
    col3.metric("✅ Completed", completed_count)
# ACHIEVEMENTS PAGE
elif st.session_state.page == "Achievements":
    st.title("🏆 Achievements")
    st.write("Celebrate your progress and unlock new achievements!")
    if st.button("← Back to Dashboard"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    unlocked_count = len(unlocked_achievements)
    total_achievements = len(achievements_list)
    col1, col2 = st.columns(2)
    col1.metric(
        "🏆 Unlocked",
        f"{unlocked_count}/{total_achievements}"
    )
    col2.metric(
        "🔒 Remaining",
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
                    st.info("🔒 Not unlocked yet")
# AI STUDY ASSISTANT
elif st.session_state.page == "AI Assistant":
    st.title("🤖 AI Study Assistant")
    st.write("Your personal study assistant.")
    st.divider()
    # SMART TASK RECOMMENDATIONS
    st.subheader("🎯 Smart Task Recommendations")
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
                f"📌 **{task[1]}**\n\n"
                f"Subject: {task[2]}\n\n"
                f"Deadline: {task[4] or 'Not set'}\n\n"
                f"Priority: {priority_label(task[5])}"
            )
    else:
        st.success("🎉 No active tasks! You are all caught up.")
    st.divider()
    # PERSONALIZED STUDY PLAN
    st.subheader("📅 Personalized Study Plan")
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
    # CHAT MODES
    st.subheader("💬 Chat with your assistant")
    modes = [
        "Explain a topic",
        "Create a study plan",
        "Create a quiz",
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
    # STUDY CONTEXT
    study_context = build_study_context(all_tasks)
    with st.expander("📚 My study context"):
        st.write(f"Total tasks: {total}")
        st.write(f"Completed: {completed}")
        st.write(f"Active: {active}")
        st.json(study_context)
    # CHAT HISTORY
    if "assistant_messages" not in st.session_state:
        st.session_state.assistant_messages = []
    for message in st.session_state.assistant_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    # CHAT INPUT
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
    # EXPORT CHAT
    st.subheader("📥 Export Chat")
    if st.session_state.assistant_messages:
        chat_text = ""
        for message in st.session_state.assistant_messages:
            role = message["role"].upper()
            chat_text += (
                f"{role}:\n"
                f"{message['content']}\n\n"
            )
        st.download_button(
            label="📄 Download chat",
            data=chat_text,
            file_name="study_assistant_chat.txt",
            mime="text/plain"
        )
        if st.button("🗑️ Clear chat"):
            st.session_state.assistant_messages = []
            st.rerun()
    else:
        st.info("Your chat history is empty.")
# QUIZ PAGE
elif st.session_state.page == "Quiz":
    st.title("📝 Study Quiz")
    st.write("Test your knowledge and track your progress!")
    if st.button("← Back to Dashboard"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    subject = st.selectbox(
        "Choose subject:",
        get_quiz_subjects()
    )
    topics = get_quiz_topics(subject)
    topic = st.selectbox(
        "Choose topic:",
        topics
    )
    if st.button("🚀 Start Quiz"):
        questions = generate_quiz(subject, topic)
        st.session_state.quiz_questions = questions
        st.session_state.quiz_subject = subject
        st.session_state.quiz_topic = topic
        st.session_state.quiz_submitted = False
        st.session_state.quiz_saved = False
        st.session_state.quiz_answers = {}
        st.rerun()
    if (
        "quiz_questions" in st.session_state
        and st.session_state.quiz_questions
    ):
        questions = st.session_state.quiz_questions
        st.divider()
        st.subheader(
            f"📚 {st.session_state.quiz_subject}: "
            f"{st.session_state.quiz_topic}"
        )
        if not st.session_state.quiz_submitted:
            with st.form("quiz_form"):
                answers = {}
                for index, question in enumerate(questions):
                    st.markdown(
                        f"**Question {index + 1}: "
                        f"{question['question']}**"
                    )
                    answers[index] = st.radio(
                        "Choose your answer:",
                        question["options"],
                        key=f"quiz_answer_{index}",
                        index=None
                    )
                    st.divider()
                submitted = st.form_submit_button(
                    "✅ Submit Answers"
                )
            if submitted:
                st.session_state.quiz_answers = answers
                st.session_state.quiz_submitted = True
                st.rerun()
        else:
            result = check_quiz_answers(
                questions,
                st.session_state.quiz_answers
            )
            # SAVE QUIZ RESULT ONCE
            if not st.session_state.get("quiz_saved", False):
                cursor.execute("""
                    INSERT INTO quiz_results (
                        subject,
                        topic,
                        correct,
                        total,
                        percentage
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    st.session_state.quiz_subject,
                    st.session_state.quiz_topic,
                    result["correct"],
                    result["total"],
                    result["percentage"]
                ))
                conn.commit()
                st.session_state.quiz_saved = True
            st.subheader("🏆 Your Results")
            col1, col2, col3 = st.columns(3)
            col1.metric("Correct", result["correct"])
            col2.metric("Total", result["total"])
            col3.metric(
                "Score",
                f"{result['percentage']:.0f}%"
            )
            st.progress(result["percentage"] / 100)
            if result["percentage"] == 100:
                st.success("Excellent! All answers are correct!")
            elif result["percentage"] >= 60:
                st.success("Good job! Keep practicing!")
            else:
                st.info("Keep learning. You can try again!")
            st.divider()
            st.subheader("📖 Answer Review")
            for index, item in enumerate(result["results"], start=1):
                st.markdown(
                    f"**Question {index}: {item['question']}**"
                )
                if item["is_correct"]:
                    st.success(
                        f"Your answer: {item['user_answer']}"
                    )
                else:
                    st.error(
                        f"Your answer: {item['user_answer']}"
                    )
                    st.info(
                        f"Correct answer: {item['correct_answer']}"
                    )
                st.caption(item["explanation"])
                st.divider()
            if st.button("🔄 Try Again"):
                st.session_state.quiz_submitted = False
                st.session_state.quiz_answers = {}
                st.session_state.quiz_saved = False
                st.rerun()
            if st.button("🆕 Choose Another Quiz"):
                del st.session_state.quiz_questions
                st.session_state.quiz_submitted = False
                st.session_state.quiz_answers = {}
                st.session_state.quiz_saved = False
                st.rerun()
# QUIZ HISTORY PAGE
elif st.session_state.page == "Quiz History":
    st.title("📊 Quiz History")
    st.write("Review your previous quiz attempts.")
    if st.button("← Back to Dashboard"):
        st.session_state.page = "Dashboard"
        st.rerun()
    st.divider()
    cursor.execute("""
        SELECT id, subject, topic, correct, total,
               percentage, completed_at
        FROM quiz_results
        ORDER BY id DESC
    """)
    history = cursor.fetchall()
    if history:
        total_attempts = len(history)
        average_score = sum(
            row[5] for row in history
        ) / total_attempts
        best_score = max(row[5] for row in history)
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Attempts", total_attempts)
        col2.metric("Average Score", f"{average_score:.1f}%")
        col3.metric("Best Score", f"{best_score:.1f}%")
        st.divider()
        st.subheader("📚 Previous Attempts")
        for row in history:
            quiz_id = row[0]
            subject = row[1]
            topic = row[2]
            correct = row[3]
            total = row[4]
            percentage = row[5]
            completed_at = row[6]
            with st.expander(
                f"{subject} — {topic} | {percentage:.0f}%"
            ):
                st.write(f"**Date:** {completed_at}")
                st.write(f"**Correct answers:** {correct}/{total}")
                st.progress(percentage / 100)
                if percentage >= 90:
                    st.success("Excellent result!")
                elif percentage >= 60:
                    st.info("Good result! Keep practicing.")
                else:
                    st.warning("More practice will help.")
                if st.button(
                    "🗑️ Delete this attempt",
                    key=f"delete_quiz_{quiz_id}"
                ):
                    cursor.execute(
                        "DELETE FROM quiz_results WHERE id = ?",
                        (quiz_id,)
                    )
                    conn.commit()
                    st.rerun()
    else:
        st.info("You haven't completed any quizzes yet.")
conn.close()
