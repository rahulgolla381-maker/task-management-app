# Task Management Application

A full-stack Task Management Application featuring a responsive user interface, analytics charts, user authentication, and a RESTful API. Built with Flask, SQLite, SQLAlchemy, Bootstrap 5, and Chart.js.

## Features

- **Authentication System:** Secure registration, login, and logout using session management. Password hashing is implemented with `Werkzeug`.
- **Analytics Dashboard:** Welcome message, aggregate task counters (Total, Completed, Pending, Overdue), task completion progress bar, and two interactive Chart.js visualizations (Task Status Distribution, and Tasks by Priority).
- **Task CRUD (Create, Read, Update, Delete):** Quick task creation, toggling status, editing, and deleting items.
- **Search & Filters:** Search for tasks by title keywords, and filter tasks by Priority, Status, or Category.
- **Task Categories:** Organize tasks into **Personal**, **Work**, **Study**, and **Other**.
- **Dark Mode Support:** Smooth light/dark theme transition toggle. Choice persists in browser `localStorage`.
- **Task Modifying Timestamp:** Tracks when tasks were created and automatically saves the modification timestamp (`updated_at`).
- **Pagination:** Handles pagination for task cards (6 per page) while preserving active search and filters.
- **RESTful API:** Full API endpoints with security access checks (returning `401 Unauthorized` for unauthenticated requests).

---

## Folder Structure

```text
task_management_app/
│
├── app/
│   ├── __init__.py         # Flask app initialization and configuration
│   ├── models.py           # SQLAlchemy database schemas (User, Task)
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py         # Sign-in, Register, Sign-out handlers & login_required decorator
│   │   ├── main.py         # Dashboard views, Task grid list views, CRUD endpoints
│   │   └── api.py          # RESTful JSON API endpoints
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css   # Custom CSS theme variables, glassmorphism, responsive styles
│   │   └── js/
│   │       └── main.js     # Client logic: Dark mode toggle, edit-modal data population, Chart.js configs
│   │
│   └── templates/
│       ├── base.html       # Base HTML template containing navbar, sidebar, alerts and scripts
│       ├── login.html      # Account Sign-in page
│       ├── register.html   # Account Sign-up page
│       ├── dashboard.html  # Main analytics dashboard
│       └── tasks.html      # Task grid with search filters, pagination, and modals
│
├── instance/
│   └── database.db         # Local SQLite Database (auto-generated)
│
├── requirements.txt        # Application package dependencies
├── run.py                  # Entry execution script to run Flask
├── seed.py                 # Seeds database with sample user and tasks
└── test_app.py             # Integration test suite for auth, CRUD, and REST APIs
```

---

## Setup & Installation

### 1. Clone or navigate to the directory
```bash
cd C:\Users\Rahul\.gemini\antigravity\scratch\task_management_app
```

### 2. Create and Activate a Virtual Environment
**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create and Seed Database
Generate the tables and seed default user accounts (`demo` / `password123`) and sample tasks:
```bash
python seed.py
```

### 5. Run Verification Tests
Verify all system integrations, auth checks, and API services:
```bash
python test_app.py
```

### 6. Run the Application
Start the development server:
```bash
python run.py
```
Open [http://localhost:5000](http://localhost:5000) in your web browser.

---

## REST API Documentation

All API endpoints are prefixed with `/api` and require a logged-in session. If accessed without authentication, the server returns `{"error": "Unauthorized. Please log in."}` with HTTP status code `401`.

### 1. Get All Tasks
- **URL:** `/api/tasks`
- **Method:** `GET`
- **Response:** JSON list of task objects
- **Response Code:** `200 OK`

### 2. Get Single Task
- **URL:** `/api/tasks/<id>`
- **Method:** `GET`
- **Response:** JSON task object
- **Response Code:** `200 OK` or `404 Not Found`

### 3. Create Task
- **URL:** `/api/tasks`
- **Method:** `POST`
- **Request Body (JSON):**
  ```json
  {
    "title": "Build Presentation Slides",
    "description": "Prepare deck for team meeting",
    "priority": "High",
    "category": "Work",
    "due_date": "2026-06-25"
  }
  ```
- **Response:** JSON created task object
- **Response Code:** `201 Created` or `400 Bad Request`

### 4. Update Task
- **URL:** `/api/tasks/<id>`
- **Method:** `PUT`
- **Request Body (JSON):** Any fields you want to update (e.g. `status`, `title`, `priority`):
  ```json
  {
    "title": "Completed Presentation Slides",
    "status": "Completed"
  }
  ```
- **Response:** JSON updated task object
- **Response Code:** `200 OK`, `400 Bad Request`, or `404 Not Found`

### 5. Delete Task
- **URL:** `/api/tasks/<id>`
- **Method:** `DELETE`
- **Response:**
  ```json
  {
    "message": "Task deleted successfully"
  }
  ```
- **Response Code:** `200 OK` or `404 Not Found`
