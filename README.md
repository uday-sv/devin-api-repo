# Employee Management System

A full-stack CRUD (Create, Read, Update, Delete) application for managing
employee records, built with **FastAPI** (REST API backend) and **Streamlit**
(web UI frontend), with **Pydantic** for data validation and **pytest** for
automated testing.

> **About this project:** This project was created for learning purposes —
> to understand and explore the usage of the **Devin AI tool**
> (https://devin.ai), an AI coding agent, by having it implement a complete
> application end-to-end: API design, validation, testing, a web UI, and
> version control with Git.

## Features

- Add a new employee with name, email, department, and salary
- Retrieve a single employee or list all employees
- Update employee information (partial updates supported)
- Delete an employee
- Server-side validation of all inputs via Pydantic
- Auto-generated interactive API documentation (Swagger UI)
- Simple browser-based UI for non-technical users
- Unit tests covering every endpoint, including validation and error cases

## Tech Stack

| Component   | Technology                          |
|-------------|-------------------------------------|
| REST API    | FastAPI, Uvicorn, Pydantic          |
| Web UI      | Streamlit                           |
| HTTP client | Requests                            |
| Testing     | pytest, FastAPI TestClient (httpx)  |

## Project Structure

```
devin-api-repo/
├── main.py               # FastAPI application — all endpoints & models
├── app.py                # Streamlit web UI (talks to the API over HTTP)
├── tests/
│   └── test_main.py      # pytest unit tests for all endpoints
├── requirements.txt      # Pinned Python dependencies
├── .streamlit/
│   └── config.toml       # UI theme (colors, font)
└── README.md
```

## How It Works

The app is split into two parts that run as separate processes:

1. **Backend (`main.py`)** — A FastAPI application exposing REST endpoints.
   Employee data is stored in an in-memory Python dictionary, and each
   employee gets an auto-incremented integer ID. Pydantic models validate
   every request body: the email must be valid, salary cannot be negative,
   and required fields cannot be empty. Invalid input is rejected with a
   `422 Unprocessable Entity` response before reaching any logic.

2. **Frontend (`app.py`)** — A Streamlit web app with three tabs:
   - **Employees** — a styled table listing all employees
   - **Add Employee** — a form that creates an employee via `POST /employees`
   - **Edit / Delete** — pick an employee, update fields via `PUT`, or
     remove them via `DELETE`

   The UI never touches the data directly — it calls the REST API over
   HTTP, so all server-side validation applies.

## Setup

Requires Python 3.10+.

```bash
# Clone the repository
git clone https://github.com/uday-sv/devin-api-repo.git
cd devin-api-repo

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Application

You need **two terminals** — one for the API, one for the UI.

**Terminal 1 — start the REST API:**

```bash
uvicorn main:app --port 8000 --reload
```

**Terminal 2 — start the web UI:**

```bash
streamlit run app.py
```

Then open:

| URL                        | What you get                        |
|----------------------------|-------------------------------------|
| http://localhost:8501      | The Streamlit web UI                |
| http://localhost:8000/docs | Swagger UI (interactive API docs)   |
| http://localhost:8000/redoc| ReDoc API documentation             |

## API Endpoints

| Method | Path              | Description               | Success code |
|--------|-------------------|---------------------------|--------------|
| POST   | `/employees`      | Add an employee           | 201          |
| GET    | `/employees`      | List all employees        | 200          |
| GET    | `/employees/{id}` | Retrieve employee details | 200          |
| PUT    | `/employees/{id}` | Update employee info      | 200          |
| DELETE | `/employees/{id}` | Delete an employee        | 204          |

### Employee fields

| Field        | Type   | Validation                    |
|--------------|--------|-------------------------------|
| `id`         | int    | Auto-assigned by the server   |
| `name`       | string | Required, 1–100 characters    |
| `email`      | string | Required, valid email format  |
| `department` | string | Required, 1–50 characters     |
| `salary`     | float  | Required, must be ≥ 0         |

### Example requests

```bash
# Create an employee
curl -X POST http://localhost:8000/employees \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Smith", "email": "alice@example.com",
       "department": "Engineering", "salary": 95000}'

# List all employees
curl http://localhost:8000/employees

# Get one employee
curl http://localhost:8000/employees/1

# Update an employee (only send the fields to change)
curl -X PUT http://localhost:8000/employees/1 \
  -H "Content-Type: application/json" \
  -d '{"salary": 105000}'

# Delete an employee
curl -X DELETE http://localhost:8000/employees/1
```

## Running the Tests

With the virtual environment activated:

```bash
pytest tests/ -v
```

The suite contains **13 tests** covering:

- Creating employees and verifying the response
- Validation failures: invalid email, negative salary, missing fields (422)
- Listing and retrieving employees
- 404 responses for missing employees
- Updating employees (including partial updates and invalid payloads)
- Deleting employees
- Availability of the auto-generated API docs

Expected result: **13 passed**.

## Notes & Limitations

- **Data is not persisted** — employees are stored in memory, so all records
  are lost when the API restarts. For a production version, swap the
  dictionary for a database such as SQLite or PostgreSQL.
- The UI assumes the API is running at `http://localhost:8000`. To point it
  elsewhere, change `API_URL` at the top of `app.py`.

## Acknowledgements

Built with the help of [Devin](https://devin.ai) — Cognition's AI software
engineer — as a hands-on exercise to understand how AI coding agents take a
task from a GitHub issue to a working, tested application.
