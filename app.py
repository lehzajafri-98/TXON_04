import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

DB_NAME = "tasks.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_task(title, category, priority, due_date):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, category, priority, due_date, status) VALUES (?, ?, ?, ?, ?)",
        (title, category, priority, str(due_date), "Pending")
    )
    conn.commit()
    conn.close()

def get_tasks(filter_status, filter_priority, search_text):
    conn = sqlite3.connect(DB_NAME)
    query = "SELECT id, title, category, priority, due_date, status FROM tasks WHERE 1=1"
    params = []

    if filter_status != "All":
        query = query + " AND status = ?"
        params.append(filter_status)

    if filter_priority != "All":
        query = query + " AND priority = ?"
        params.append(filter_priority)

    if search_text != "":
        query = query + " AND title LIKE ?"
        params.append("%" + search_text + "%")

    query = query + " ORDER BY due_date ASC"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df

def get_all_stats():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT status, priority FROM tasks", conn)
    conn.close()
    return df

def mark_completed(task_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET status = 'Completed' WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

def reopen_task(task_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET status = 'Pending' WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

st.set_page_config(page_title="TaskFlow Manager - TXON_04", layout="wide")
init_db()

st.title("TaskFlow - Smart Task Manager")
st.write("Track your internship, study, and personal tasks with priority levels, due dates, and SQLite database storage.")

# Live Dashboard Metrics
stats_df = get_all_stats()
total_count = len(stats_df)
completed_count = len(stats_df[stats_df["status"] == "Completed"]) if total_count > 0 else 0
pending_count = total_count - completed_count
high_priority_count = len(stats_df[(stats_df["priority"] == "High") & (stats_df["status"] == "Pending")]) if total_count > 0 else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Tasks", str(total_count))
m2.metric("Pending", str(pending_count))
m3.metric("Completed", str(completed_count))
m4.metric("High Priority Left", str(high_priority_count))

if total_count > 0:
    progress_value = completed_count / total_count
    st.progress(progress_value)
    st.caption("Overall Progress: " + str(int(progress_value * 100)) + "% completed")

st.divider()

# Sidebar for Adding a New Task
st.sidebar.header("Add New Task")
title_input = st.sidebar.text_input("Task Title")
category_input = st.sidebar.selectbox("Category", ["Work", "Study", "Personal", "Internship", "Other"])
priority_input = st.sidebar.selectbox("Priority", ["High", "Medium", "Low"])
due_date_input = st.sidebar.date_input("Due Date", date.today())

if st.sidebar.button("Save Task"):
    if title_input.strip() == "":
        st.sidebar.warning("Please enter a task title.")
    else:
        add_task(title_input.strip(), category_input, priority_input, due_date_input)
        st.sidebar.success("Task added to database!")
        st.rerun()

# Search and Filters
f1, f2, f3 = st.columns([4, 2, 2])
with f1:
    search_text = st.text_input("Search by task title...")
with f2:
    filter_status = st.selectbox("Filter by Status", ["All", "Pending", "Completed"])
with f3:
    filter_priority = st.selectbox("Filter by Priority", ["All", "High", "Medium", "Low"])

# Display Tasks
tasks_df = get_tasks(filter_status, filter_priority, search_text.strip())

st.subheader("Task List")
if len(tasks_df) == 0:
    st.info("No matching tasks found. Use the sidebar to add a new task.")
else:
    for index, row in tasks_df.iterrows():
        task_id = int(row["id"])
        title = str(row["title"])
        category = str(row["category"])
        priority = str(row["priority"])
        due = str(row["due_date"])
        status = str(row["status"])

        c1, c2, c3, c4, c5 = st.columns([4, 2, 2, 2, 2])

        with c1:
            if status == "Completed":
                st.write("~~" + title + "~~")
            else:
                st.write("**" + title + "**")
        with c2:
            st.write(category + " | " + priority)
        with c3:
            st.write("Due: " + due)
        with c4:
            if status == "Pending":
                if st.button("Complete", key="done_" + str(task_id)):
                    mark_completed(task_id)
                    st.rerun()
            else:
                if st.button("Undo", key="undo_" + str(task_id)):
                    reopen_task(task_id)
                    st.rerun()
        with c5:
            if st.button("Delete", key="del_" + str(task_id)):
                delete_task(task_id)
                st.rerun()

    st.divider()
    with st.expander("View Full Table & Export CSV"):
        st.dataframe(tasks_df, use_container_width=True)
        csv_data = tasks_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Tasks as CSV",
            data=csv_data,
            file_name="my_tasks.csv",
            mime="text/csv"
        )