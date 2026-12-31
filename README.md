# TXON_04 - TaskFlow (Web Task Manager App)

This is my Week 4 task for the TXON Python Development Internship. It is an interactive web application built with Python, Streamlit, and SQLite that allows users to manage daily tasks directly in the browser with full database persistence.

## Features

- Live Dashboard Metrics: Shows total tasks, pending count, completed count, high-priority tasks left, and an overall progress bar.
- SQLite Database: Stores all task records permanently in a local `tasks.db` file so data stays saved across sessions.
- Categories, Priorities & Due Dates: Add tasks with category tags (Work, Study, Internship, etc.), priority levels (High, Medium, Low), and due dates.
- Search & Filter: Filter tasks by status or priority and search by title in real time.
- Interactive Controls: Mark tasks as completed, undo completion, or delete tasks with a single click.
- Table View & CSV Export: Expandable table view with one-click CSV download.

## How to Run

1. Install the required libraries:

```bash
pip install -r requirements.txt
