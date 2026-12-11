# Finance API - Personal Income & Expense Tracker

## 1. Project overview
A small REST API built with **FastAPI** and **SQLite** to store personal income and
expense records. It was written without any ORM: all SQL is written by hand.

## 2. Features
- Create, list, read and delete financial records
- `X-Token` header authentication on every endpoint
- Input validation with Pydantic v2
- Request logging middleware (method, path, status, time)
- Database and table are created automatically at startup
- Automated tests with an isolated temporary database

## 3. Technologies used
Python 3.11+, FastAPI, Uvicorn, SQLite, aiosqlite, Pydantic v2, pytest, HTTPX.

## 4. Folder structure
```
finance_api/
├── main.py          # app, startup, logging middleware
├── database.py      # all SQL queries (aiosqlite)
├── schemas.py       # Pydantic models
├── auth.py          # X-Token dependency
├── routers/
│   ├── __init__.py
│   └── records.py   # the 4 endpoints
├── tests/
│   └── test_records.py
├── requirements.txt
├── README.md
├── .gitignore
└── screenshots/
    └── README.md
```

## 5. Installation
**Windows**
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
**Linux / macOS**
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 6. Run the API
From inside the `finance_api` folder:
```
uvicorn main:app --reload
```
The API runs at http://127.0.0.1:8000. `finance.db` is created automatically.

## 7. Endpoints
| Method | Path | Description | Success | Errors |
|--------|------|-------------|---------|--------|
| POST | /records | Create a record | 201 | 401, 422 |
| GET | /records | List all records | 200 | 401 |
| GET | /records/{record_id} | Get one record | 200 | 401, 404, 422 |
| DELETE | /records/{record_id} | Delete a record | 200 | 401, 404, 422 |

## 8. Example POST body
```json
{
  "title": "Monthly salary",
  "amount": 1500.50,
  "type": "income",
  "date": "2026-01-31",
  "category": "Work"
}
```
`type` must be `"income"` or `"expense"`. Do not send an `id`.

## 9. Authentication (X-Token)
Every request needs the header `X-Token: secret-token-123`.
To change the token, set the `API_TOKEN` environment variable before starting the server
(Windows PowerShell: `$env:API_TOKEN="my-token"`; Linux: `export API_TOKEN=my-token`).
Example:
```
curl -H "X-Token: secret-token-123" http://127.0.0.1:8000/records
```

## 10. Swagger UI
Open http://127.0.0.1:8000/docs. For each endpoint click **Try it out**, type the token
into the `x-token` field, and click **Execute**.

## 11. Database
SQLite file `finance.db` (next to `main.py`), created at startup. Table `records`:

| Column | Type |
|--------|------|
| id | INTEGER PRIMARY KEY AUTOINCREMENT |
| title | TEXT NOT NULL |
| amount | REAL NOT NULL |
| type | TEXT NOT NULL |
| date | TEXT NOT NULL (ISO format `YYYY-MM-DD`) |
| category | TEXT NOT NULL |

`finance.db` is in `.gitignore` and must not be committed.

## 12. Error status codes
| Code | Meaning |
|------|---------|
| 401 | X-Token missing or wrong |
| 404 | Record id does not exist |
| 422 | Invalid body (bad amount, type, title, date, category) |

## 13. Testing
```
pip install -r requirements.txt
pytest
```
Tests set `FINANCE_DB_PATH` to a temporary file, so your real `finance.db` is never touched.

## 14. AI usage disclosure
An AI coding assistant (Antigravity, running a Claude model) generated the code, tests, README draft and
the Swagger UI screenshots for this project. It ran the tests, started the server and drove a headless
Microsoft Edge browser to capture the 7 screenshots in `screenshots/` from the real running Swagger UI.
The student must understand and be able to explain all of it.

> **TODO (student):** add what YOU did yourself (what you read, changed, tested, or asked the AI),
> and anything you rewrote in this README.

_(your notes here)_
## 15. Screenshots
Genuine Swagger UI screenshots (taken from the running API) are in [`screenshots/`](screenshots/):
`01_post_201.png`, `02_get_all_200.png`, `03_get_one_200.png`, `04_delete_200.png`,
`05_unauthorized_401.png`, `06_not_found_404.png`, `07_validation_422.png`.
---

## Assignment questions

> **DRAFT ANSWERS - these are suggestions only. You must understand them and rewrite
> them in your own words before submission.**

**1. Why a middleware or a dependency for token authentication? One advantage?**
*Draft:* I used a FastAPI dependency (`verify_token` in `auth.py`) attached to the records
router. An advantage is that it is explicit and visible in the code, and FastAPI shows the
`X-Token` header in Swagger UI. A middleware would also run for `/docs`, so it would need
extra exceptions.

**2. Why are parameterized queries safer than f-strings? Example of harmful input?**
*Draft:* With `?` placeholders the database receives the SQL and the values separately, so
a value is always treated as data and never as SQL code. With an f-string, a title like
`x'); DROP TABLE records;--` would close the string and run a second command that deletes
the table. Parameterized queries store that text harmlessly.

**3. Difference between RecordCreate and RecordResponse? Why separate?**
*Draft:* `RecordCreate` describes what the client may send (no `id`), with validation rules.
`RecordResponse` describes what the server returns and includes the database-generated `id`.
Keeping them separate stops clients from choosing their own id and lets input and output
rules change independently.

**4. What happens step by step on POST /records with a valid token and body?**
*Draft:*
1. Uvicorn receives the request and passes it to the app in `main.py`.
2. The logging middleware in `main.py` starts a timer.
3. FastAPI routes it to `routers/records.py` (`create_record`).
4. Before the function body runs, FastAPI runs the dependency in `auth.py` (checks `X-Token`; a wrong token stops here with 401) and validates the JSON body with `RecordCreate` from `schemas.py` (invalid body gives 422).
5. The endpoint function in `routers/records.py` starts running.
6. `routers/records.py` calls `database.py`, which runs `INSERT INTO records ...` and commits.
7. The saved row is read back with `SELECT`, and `RecordResponse` (`schemas.py`) shapes it.
8. The middleware prints the log line and the client gets `201` with the record.

**5. What was the hardest bug you encountered, and how did you fix it?**

> **TODO (student):** Write about a REAL problem you met while working on this project, what
> you tried, and how you fixed it. Do not invent one.

_(your answer here)_