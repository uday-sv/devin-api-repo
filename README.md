# Employee Management API

A CRUD REST API for managing employees, built with FastAPI and Pydantic.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

Interactive API documentation (Swagger UI) is available at `http://localhost:8000/docs`.

## Endpoints

| Method | Path                  | Description              |
|--------|-----------------------|--------------------------|
| POST   | `/employees`          | Add an employee          |
| GET    | `/employees`          | List all employees       |
| GET    | `/employees/{id}`     | Retrieve employee details |
| PUT    | `/employees/{id}`     | Update employee info     |
| DELETE | `/employees/{id}`     | Delete an employee       |

## Tests

```bash
pytest tests/ -v
```
