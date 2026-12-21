

from datetime import date, timedelta


# ==========================================
# STUDY CONTEXT
# ==========================================

def build_study_context(tasks):

    context = []

    for task in tasks:

        context.append({
            "id": task[0],
            "task": task[1],
            "subject": task[2],
            "completed": bool(task[3]),
            "deadline": task[4],
            "priority": task[5],
            "planned_date": task[6],
            "notes": task[7],
            "status": task[8]
        })

    return context


# ==========================================
# ACTIVE TASKS
# ==========================================

def get_active_tasks(tasks):

    return [
        task for task in tasks
        if task[3] == 0
    ]


# ==========================================
# SMART TASK RECOMMENDATIONS
# ==========================================

def get_smart_recommendations(tasks):

    today = date.today()

    active_tasks = get_active_tasks(tasks)

    def task_score(task):

        score = 0

        deadline = task[4]
        priority = task[5]

        if deadline:

            try:
                deadline_date = date.fromisoformat(deadline)

                if deadline_date < today:
                    score += 100

                elif deadline_date == today:
                    score += 80

                elif deadline_date <= today + timedelta(days=2):
                    score += 60

                elif deadline_date <= today + timedelta(days=7):
                    score += 40

            except ValueError:
                pass

        priority_scores = {
            "High": 30,
            "Medium": 20,
            "Low": 10
        }

        score += priority_scores.get(priority, 0)

        return score

    return sorted(
        active_tasks,
        key=task_score,
        reverse=True
    )


# ==========================================
# PERSONALIZED STUDY PLAN
# ==========================================

def get_personalized_study_plan(tasks, days=7):

    today = date.today()

    end_date = today + timedelta(days=days - 1)

    active_tasks = get_active_tasks(tasks)

    weekly_tasks = []

    for task in active_tasks:

        planned_date = task[6]

        if not planned_date:
            continue

        try:
            planned = date.fromisoformat(planned_date)

            if today <= planned <= end_date:
                weekly_tasks.append(task)

        except ValueError:
            pass

    return sorted(
        weekly_tasks,
        key=lambda task: task[6]
    )


# ==========================================
# GENERATE ASSISTANT REPLY
# ==========================================

def generate_assistant_reply(message, mode, tasks):

    message = message.strip()

    if not message:
        return "Please enter a question."

    active_tasks = get_active_tasks(tasks)

    today = date.today()

    # EXPLAIN A TOPIC

    if mode == "Explain a topic":

        return f"""
Let's study: {message}

Here is a simple way to understand this topic:

1. Start with the basic definition.
2. Identify the main ideas.
3. Divide the topic into smaller sections.
4. Find examples.
5. Write a summary in your own words.
6. Test yourself without looking at your notes.

Study tip:
Try explaining the topic as if you were teaching another student.

This is a predefined template, not an AI-generated explanation.
"""

    # CREATE A STUDY PLAN

    elif mode == "Create a study plan":

        if not active_tasks:
            return "You have no active tasks. Your planner is clear!"

        sorted_tasks = get_smart_recommendations(tasks)

        reply = "YOUR PERSONAL STUDY PLAN\n\n"

        for index, task in enumerate(sorted_tasks[:7], start=1):

            reply += (
                f"{index}. {task[1]}\n"
                f"   Subject: {task[2]}\n"
                f"   Deadline: {task[4] or 'Not set'}\n"
                f"   Priority: {task[5] or 'Medium'}\n\n"
            )

        reply += "Start with the tasks that have the closest deadlines."

        return reply

    # CREATE A QUIZ

    elif mode == "Create a quiz":

        return f"""
PRACTICE QUIZ

Topic: {message}

Question 1:
What is the main idea of this topic?

Question 2:
Explain one important concept in your own words.

Question 3:
Give an example related to this topic.

Question 4:
What are the most important facts to remember?

Question 5:
Summarize the topic in three sentences.

Challenge:
Try answering all questions without using your notes.

This is a predefined template, not an AI-generated quiz.
"""

    # STUDY ADVICE

    elif mode == "Study advice":

        if not active_tasks:

            return """
You currently have no active tasks!

You can:
1. Review previous topics.
2. Prepare for upcoming lessons.
3. Organize your notes.
4. Set new learning goals.
"""

        overdue_tasks = []

        for task in active_tasks:

            if task[4]:

                try:
                    deadline = date.fromisoformat(task[4])

                    if deadline < today:
                        overdue_tasks.append(task)

                except ValueError:
                    pass

        if overdue_tasks:

            reply = "You have tasks with past deadlines:\n\n"

            for task in overdue_tasks[:5]:
                reply += f"- {task[1]} ({task[2]})\n"

            reply += "\nStart by choosing one manageable next step."

            return reply

        return """
Here are some study recommendations:

1. Start with your most important task.
2. Divide difficult subjects into smaller topics.
3. Take regular short breaks.
4. Review your notes after studying.
5. Track your progress in Study Planner.

Remember:
Consistency is more important than trying to do everything at once.
"""

    return "Please select a valid assistant mode."


# ==========================================
# EXPORT CHAT HISTORY
# ==========================================

def export_chat_history(messages):

    chat_text = ""

    for message in messages:

        role = message["role"].upper()

        content = message["content"]

        chat_text += (
            f"{role}:\n"
            f"{content}\n\n"
        )

    return chat_text

# ==========================================
# QUIZ SYSTEM
# ==========================================

QUIZ_DATABASE = {

    "Mathematics": {
        "Algebra": [
            {
                "question": "What is 5 + 7?",
                "options": ["10", "11", "12", "13"],
                "answer": "12",
                "explanation": "5 + 7 = 12."
            },
            {
                "question": "What is 3 × 4?",
                "options": ["7", "12", "14", "16"],
                "answer": "12",
                "explanation": "3 multiplied by 4 equals 12."
            },
            {
                "question": "Solve: 10 - 6.",
                "options": ["2", "3", "4", "5"],
                "answer": "4",
                "explanation": "10 - 6 = 4."
            }
        ]
    },

    "Biology": {
        "Cell Biology": [
            {
                "question": "What is the basic unit of life?",
                "options": [
                    "Atom",
                    "Cell",
                    "Organ",
                    "Tissue"
                ],
                "answer": "Cell",
                "explanation": "The cell is the basic structural and functional unit of life."
            },
            {
                "question": "Which organelle produces most cellular energy?",
                "options": [
                    "Nucleus",
                    "Ribosome",
                    "Mitochondrion",
                    "Vacuole"
                ],
                "answer": "Mitochondrion",
                "explanation": "Mitochondria produce most of the cell's ATP."
            }
        ]
    },

    "Computer Science": {
        "Python Basics": [
            {
                "question": "Which keyword defines a function in Python?",
                "options": ["function", "def", "fun", "create"],
                "answer": "def",
                "explanation": "Python uses the def keyword to define functions."
            },
            {
                "question": "Which data type stores True or False?",
                "options": ["str", "int", "bool", "list"],
                "answer": "bool",
                "explanation": "The bool type represents True and False."
            },
            {
                "question": "What does len() do in Python?",
                "options": [
                    "Deletes an object",
                    "Returns the length",
                    "Creates a variable",
                    "Prints text"
                ],
                "answer": "Returns the length",
                "explanation": "len() returns the number of items in an object."
            }
        ]
    }
}


def get_quiz_subjects():

    return list(QUIZ_DATABASE.keys())


def get_quiz_topics(subject):

    return list(QUIZ_DATABASE.get(subject, {}).keys())


def generate_quiz(subject, topic):

    questions = (
        QUIZ_DATABASE
        .get(subject, {})
        .get(topic, [])
    )

    return questions.copy()


def check_quiz_answers(questions, user_answers):

    correct = 0
    results = []

    for index, question in enumerate(questions):

        user_answer = user_answers.get(index, "")
        correct_answer = question["answer"]

        is_correct = user_answer == correct_answer

        if is_correct:
            correct += 1

        results.append({
            "question": question["question"],
            "user_answer": user_answer or "No answer",
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": question["explanation"]
        })

    total = len(questions)

    percentage = (
        correct / total * 100
        if total else 0
    )

    return {
        "correct": correct,
        "total": total,
        "percentage": percentage,
        "results": results
    }

