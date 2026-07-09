import json
from pathlib import Path

import pandas as pd
import streamlit as st

# --------------------------------------------------------------------------
# Data layer
# --------------------------------------------------------------------------
DATABASE = "school_data.json"


def load_data():
    if Path(DATABASE).exists():
        with open(DATABASE, "r") as f:
            content = f.read()
            if content:
                return json.loads(content)
    return {"students": [], "teachers": []}


def save_data(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


def validate_email(email):
    return "@" in email and "." in email.split("@")[-1]


if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data


def persist():
    save_data(st.session_state.data)


# --------------------------------------------------------------------------
# Page config & styling
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="School Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0;
    }
    .sub-header {
        color: #6b7280;
        font-size: 1rem;
        margin-top: 0;
        margin-bottom: 1.5rem;
    }
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        color: white;
        text-align: center;
    }
    .stat-card h1 { margin: 0; font-size: 2rem; }
    .stat-card p { margin: 0; opacity: 0.85; font-size: 0.85rem; }
    div[data-testid="stForm"] {
        background-color: #f9fafb;
        padding: 1.5rem;
        border-radius: 14px;
        border: 1px solid #e5e7eb;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<p class="main-header">🎓 School Management System</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Register students & teachers, track grades, and look up records.</p>', unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Sidebar navigation
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Choose an action",
        [
            "🏠 Dashboard",
            "📝 Register Student",
            "📝 Register Teacher",
            "📊 Add Grades",
            "🔍 Student Details",
            "🔍 Teacher Details",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"Data file: `{DATABASE}`")

# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------
if page == "🏠 Dashboard":
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f'<div class="stat-card"><h1>{len(data["students"])}</h1><p>Students</p></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="stat-card"><h1>{len(data["teachers"])}</h1><p>Teachers</p></div>',
            unsafe_allow_html=True,
        )
    with col3:
        total_grades = sum(len(s.get("grades", {})) for s in data["students"])
        st.markdown(
            f'<div class="stat-card"><h1>{total_grades}</h1><p>Grades Recorded</p></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    tab1, tab2 = st.tabs(["👨‍🎓 Students", "👩‍🏫 Teachers"])

    with tab1:
        if data["students"]:
            rows = []
            for s in data["students"]:
                grades = s.get("grades", {})
                avg = sum(grades.values()) / len(grades) if grades else 0
                rows.append(
                    {
                        "Roll No": s["roll_no"],
                        "Name": s["name"],
                        "Age": s["age"],
                        "Email": s["email"],
                        "Subjects Graded": len(grades),
                        "Average": round(avg, 2),
                    }
                )
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No students registered yet.")

    with tab2:
        if data["teachers"]:
            df = pd.DataFrame(data["teachers"])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No teachers registered yet.")

# --------------------------------------------------------------------------
# Register Student
# --------------------------------------------------------------------------
elif page == "📝 Register Student":
    st.subheader("Register a New Student")
    with st.form("register_student", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full name")
            age = st.number_input("Age", min_value=1, max_value=120, step=1)
        with col2:
            email = st.text_input("Email")
            roll_no = st.text_input("Roll number")

        submitted = st.form_submit_button("Register Student", use_container_width=True)

    if submitted:
        if not name or not email or not roll_no:
            st.error("Please fill in all fields.")
        elif not validate_email(email):
            st.error("Invalid email address.")
        elif any(str(s["roll_no"]) == str(roll_no) for s in data["students"]):
            st.error(f"A student with roll number {roll_no} already exists.")
        else:
            data["students"].append(
                {
                    "name": name,
                    "age": int(age),
                    "email": email,
                    "roll_no": roll_no,
                    "grades": {},
                }
            )
            persist()
            st.success(f"Student '{name}' registered successfully! 🎉")

# --------------------------------------------------------------------------
# Register Teacher
# --------------------------------------------------------------------------
elif page == "📝 Register Teacher":
    st.subheader("Register a New Teacher")
    with st.form("register_teacher", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full name")
            age = st.number_input("Age", min_value=18, max_value=120, step=1)
            subject = st.text_input("Subject")
        with col2:
            email = st.text_input("Email")
            emp_id = st.text_input("Employee ID")

        submitted = st.form_submit_button("Register Teacher", use_container_width=True)

    if submitted:
        if not name or not email or not subject or not emp_id:
            st.error("Please fill in all fields.")
        elif not validate_email(email):
            st.error("Invalid email address.")
        elif any(str(t["emp_id"]) == str(emp_id) for t in data["teachers"]):
            st.error(f"A teacher with employee ID {emp_id} already exists.")
        else:
            data["teachers"].append(
                {
                    "name": name,
                    "age": int(age),
                    "email": email,
                    "emp_id": emp_id,
                    "subject": subject,
                }
            )
            persist()
            st.success(f"Teacher '{name}' registered successfully! 🎉")

# --------------------------------------------------------------------------
# Add Grades
# --------------------------------------------------------------------------
elif page == "📊 Add Grades":
    st.subheader("Add / Update a Grade")

    if not data["students"]:
        st.info("No students registered yet. Register a student first.")
    else:
        options = {f'{s["roll_no"]} — {s["name"]}': s["roll_no"] for s in data["students"]}
        with st.form("add_grades"):
            choice = st.selectbox("Select student", list(options.keys()))
            subject = st.text_input("Subject")
            marks = st.number_input("Marks", min_value=0.0, max_value=100.0, step=0.5)
            submitted = st.form_submit_button("Save Grade", use_container_width=True)

        if submitted:
            if not subject:
                st.error("Please enter a subject.")
            else:
                roll_no = options[choice]
                for s in data["students"]:
                    if s["roll_no"] == roll_no:
                        s.setdefault("grades", {})[subject] = marks
                        persist()
                        st.success(f"Grade added: {subject} = {marks} for {s['name']}")
                        break

# --------------------------------------------------------------------------
# Student Details
# --------------------------------------------------------------------------
elif page == "🔍 Student Details":
    st.subheader("Look Up a Student")

    if not data["students"]:
        st.info("No students registered yet.")
    else:
        options = {f'{s["roll_no"]} — {s["name"]}': s["roll_no"] for s in data["students"]}
        choice = st.selectbox("Select student", list(options.keys()))
        roll_no = options[choice]
        student_record = next((s for s in data["students"] if s["roll_no"] == roll_no), None)

        if student_record:
            grades = student_record.get("grades", {})
            avg = sum(grades.values()) / len(grades) if grades else 0

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Name", student_record["name"])
            col2.metric("Roll No", student_record["roll_no"])
            col3.metric("Age", student_record["age"])
            col4.metric("Average", f"{avg:.1f}")

            st.write(f"**Email:** {student_record['email']}")
            st.write("**Grades:**")
            if grades:
                df = pd.DataFrame(
                    [{"Subject": k, "Marks": v} for k, v in grades.items()]
                )
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.bar_chart(df.set_index("Subject"))
            else:
                st.info("No grades recorded yet for this student.")

# --------------------------------------------------------------------------
# Teacher Details
# --------------------------------------------------------------------------
elif page == "🔍 Teacher Details":
    st.subheader("Look Up a Teacher")

    if not data["teachers"]:
        st.info("No teachers registered yet.")
    else:
        options = {f'{t["emp_id"]} — {t["name"]}': t["emp_id"] for t in data["teachers"]}
        choice = st.selectbox("Select teacher", list(options.keys()))
        emp_id = options[choice]
        teacher_record = next((t for t in data["teachers"] if t["emp_id"] == emp_id), None)

        if teacher_record:
            col1, col2, col3 = st.columns(3)
            col1.metric("Name", teacher_record["name"])
            col2.metric("Employee ID", teacher_record["emp_id"])
            col3.metric("Age", teacher_record["age"])
            st.write(f"**Subject:** {teacher_record['subject']}")
            st.write(f"**Email:** {teacher_record['email']}")
