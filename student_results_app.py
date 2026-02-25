import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(page_title="CBC Student Result System", layout="wide")

DATA_FILE = "students.xlsx"

# CBC Subjects
subjects = [
    "English",
    "Kiswahili",
    "Mathematics",
    "Science & Technology",
    "Social Studies",
    "CRE",
    "Agriculture / Life Skills",
    "Arts & Sports"
]

columns = subjects + ["Total", "Average", "Grade", "Position"]

# -------------------------------------------------
# LOAD OR CREATE DATA
# -------------------------------------------------
if os.path.exists(DATA_FILE):
    df = pd.read_excel(DATA_FILE, index_col=0)
else:
    df = pd.DataFrame(columns=columns)

# Ensure all required columns exist
for col in columns:
    if col not in df.columns:
        df[col] = 0

# Remove extra columns & fix order
df = df[columns]

# -------------------------------------------------
# TITLE
# -------------------------------------------------
st.title("🎓 CBC Student Result Management System")

# -------------------------------------------------
# GRADE FUNCTION
# -------------------------------------------------
def calculate_grade(avg):
    if avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    elif avg >= 50:
        return "D"
    else:
        return "E"

# -------------------------------------------------
# ADD / UPDATE STUDENT
# -------------------------------------------------
st.header("➕ Add / Update Student")

edit_student = st.selectbox(
    "Select Student to Edit (Leave blank for new student)",
    [""] + df.index.tolist()
)

if edit_student:
    existing_marks = df.loc[edit_student, subjects].tolist()
else:
    existing_marks = [0] * len(subjects)

cols = st.columns(len(subjects) + 1)

student_name = cols[0].text_input("Student Name", value=edit_student)

marks = []
for i, subject in enumerate(subjects):
    mark = cols[i + 1].number_input(
        subject,
        min_value=0,
        max_value=100,
        value=int(existing_marks[i])
    )
    marks.append(mark)

if st.button("💾 Save Student"):
    if student_name.strip() == "":
        st.error("Student name cannot be empty.")
    else:
        total = sum(marks)
        average = total / len(subjects)
        grade = calculate_grade(average)

        df.loc[student_name] = marks + [total, average, grade, 0]

        # Ranking
        df["Position"] = df["Total"].rank(
            ascending=False,
            method="min"
        ).astype(int)

        df = df.sort_values("Position")

        df.to_excel(DATA_FILE)

        st.success(f"{student_name} saved successfully!")

# -------------------------------------------------
# DELETE STUDENT
# -------------------------------------------------
st.header("🗑 Delete Student")

if not df.empty:
    student_to_delete = st.selectbox("Select Student", df.index)

    if st.button("Delete Selected Student"):
        df = df.drop(student_to_delete)

        if not df.empty:
            df["Position"] = df["Total"].rank(
                ascending=False,
                method="min"
            ).astype(int)

        df.to_excel(DATA_FILE)
        st.success(f"{student_to_delete} deleted successfully.")
else:
    st.info("No students available.")

# -------------------------------------------------
# DISPLAY RESULTS
# -------------------------------------------------
st.header("📋 Student Results")

def highlight_grade(val):
    if val == "A":
        return "background-color: lightgreen; font-weight:bold"
    elif val == "B":
        return "background-color: lightblue"
    elif val == "C":
        return "background-color: yellow"
    elif val == "D":
        return "background-color: orange"
    else:
        return "background-color: red; color:white; font-weight:bold"

if not df.empty:
    st.dataframe(
        df.style.applymap(highlight_grade, subset=["Grade"]),
        use_container_width=True
    )

    # -------------------------------------------------
    # CLASS STATISTICS
    # -------------------------------------------------
    st.header("📊 Class Statistics")

    class_mean = df["Average"].mean()
    top_student = df["Total"].idxmax()

    col1, col2 = st.columns(2)

    col1.metric("Class Mean", f"{class_mean:.2f}")
    col2.metric("🏆 Top Student", top_student)

    # -------------------------------------------------
    # BAR CHART
    # -------------------------------------------------
    st.header("📈 Total Marks Chart")

    fig, ax = plt.subplots(figsize=(12, 5))
    df["Total"].plot(kind="bar", ax=ax)
    ax.set_ylabel("Total Marks")
    ax.set_xlabel("Students")
    ax.set_title("Student Total Marks")
    plt.xticks(rotation=45)

    st.pyplot(fig)

else:
    st.info("No student data available yet.")