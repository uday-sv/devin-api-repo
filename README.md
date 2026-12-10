# Employee Management System

A simple CRUD app for managing employees — **FastAPI** REST API backend,
**Streamlit** web UI, **Pydantic** validation, and **pytest** tests.

> **Note:** This project was built to explore the **Devin AI tool**
> (https://devin.ai) — an AI coding agent that read and wrote all the code,
> ran the tests, and handled git **push/pull to GitHub using a PAT**
> (Personal Access Token).

## Structure

```
main.py              # FastAPI app — endpoints & Pydantic models
app.py               # Streamlit UI (calls the API over HTTP)
tests/test_main.py   # pytest tests
.streamlit/config.toml  # UI theme
requirements.txt     # Dependencies
```

## Run

```bash
pip install -r requirements.txt

uvicorn main:app --port 8000    # terminal 1 — API
streamlit run app.py            # terminal 2 — UI at localhost:8501
```

API docs (Swagger): `http://localhost:8000/docs`

## Endpoints

| Method | Path              | Description          |
|--------|-------------------|----------------------|
| POST   | `/employees`      | Add employee         |
| GET    | `/employees`      | List all             |
| GET    | `/employees/{id}` | Get one              |
| PUT    | `/employees/{id}` | Update               |
| DELETE | `/employees/{id}` | Delete               |

Fields: `name`, `email` (validated), `department`, `salary` (≥ 0). `id` is auto-assigned.

## Tests

```bash
pytest tests/ -v   # 13 tests, all passing
```

**Note:** employees are stored in memory — data resets when the API restarts.

Built with [Devin](https://devin.ai) as a hands-on exercise in AI-assisted development.
