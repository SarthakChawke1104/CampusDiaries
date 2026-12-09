# CampusDiaries

A student CRUD API built with Python, FastAPI, SQLAlchemy, and PostgreSQL.

## Features

- Add a student.
- List students, optionally filtered by department.
- Find a student by ID.
- Update student details.
- Delete a student.

## Local Setup — Windows PowerShell

### Prerequisites

- Python 3.14
- PostgreSQL
- Git

### Download the project

```powershell
git clone https://github.com/SarthakChawke1104/CampusDiaries.git
Set-Location CampusDiaries
```

### Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

Database configuration is required before starting the application.

### Create the database and table

Ensure PostgreSQL is running. Open SQL Shell (psql) and connect using:

- Server: localhost
- Database: postgres
- Port: 5432
- Username: postgres
- Password: your local PostgreSQL password

For a fresh installation, create the database:

```sql
CREATE DATABASE campusdiaries;
```

Connect to it:

```text
\c campusdiaries
```

Create the table:

```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    department TEXT NOT NULL,
    age INTEGER NOT NULL CHECK (age > 0)
);
```

The application expects this table to exist; it does not create it automatically.
Student IDs are supplied by the client.

### Configure database credentials

Create a `.env` file beside `main.py`:

```dotenv
DB_USER=postgres
DB_PASSWORD="replace_with_your_local_password"
DB_NAME=campusdiaries
```

Replace the password placeholder locally. Do not commit your real `.env` file;
it is excluded by `.gitignore`.

The application connects to PostgreSQL at `localhost:5432`.
`database.py` loads these settings using python-dotenv.

### Start the application

From the project directory, with the virtual environment active:

```powershell
fastapi dev main.py
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

Use Swagger UI to send requests to the student endpoints.
Stop the development server with Ctrl+C.

## API Endpoints

| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| POST | `/students` | Create a student | 201 |
| GET | `/students` | List students | 200 |
| GET | `/students/{student_id}` | Find a student | 200 |
| PUT | `/students/{student_id}` | Update a student | 200 |
| DELETE | `/students/{student_id}` | Delete a student | 204 |

Filter the list by department:

```text
GET /students?department=CSE
```

Department matching is case-sensitive. No matches returns an empty list.

### Example: create a student

In Swagger UI, execute POST `/students` with an unused ID:

```json
{
  "id": 4,
  "name": "Asha",
  "email": "asha@example.com",
  "department": "CSE",
  "age": 20
}
```

A successful request returns 201 with the saved student.

For PUT requests, supply name, email, department, and age.
The path selects the student ID; updating requires all four body fields.

### Error responses

- 404: student not found.
- 409: student ID already exists.
- 422: invalid request data.

Names and departments must not be blank. Email addresses must have a valid
format, and age must be greater than zero.

## Run with Docker Compose

Start Docker Desktop and configure `.env` as described above.

From the project directory:

```powershell
docker compose up -d --build
```

Open Swagger UI:

http://127.0.0.1:8001/docs

Compose starts the API and a separate PostgreSQL database.
The database table is initialized automatically on first startup.
Existing data from a locally installed PostgreSQL server is not imported.

Database data is stored in a named Docker volume and survives container replacement.

Check service status:

```powershell
docker compose ps
```

Stop and remove the containers while retaining database data:

```powershell
docker compose down
```

Do not add `--volumes` unless you intend to delete the stored database data.

## Run automated tests

The suite uses Python's built-in `unittest`, FastAPI's test client, and real
PostgreSQL. It creates a uniquely named temporary schema, initializes it using
`init.sql`, and removes that schema afterward. It checks that the application's
existing student records remain unchanged. The database user needs permission
to create schemas (the local development configuration uses `postgres`).

With local PostgreSQL configured and your virtual environment active:

```powershell
python -B -m unittest discover -s tests -v
```

To test inside Docker, run this from the project directory after starting Compose:

```powershell
docker compose run --rm -T -v "${PWD}/tests:/app/tests:ro" -v "${PWD}/init.sql:/app/init.sql:ro" api python -B -m unittest discover -s tests -v
```

Tests cover CRUD, committed database values, department filtering and ordering,
input validation, whitespace trimming, missing records, response schemas,
the database age constraint, and simultaneous duplicate creates. The concurrency
test ensures both requests pass the preliminary lookup, then checks that the
database accepts one insert and the API returns 409 for the other.

## Project files

- `main.py`: routes, request validation, and response models.
- `database.py`: environment settings, engine, and request-scoped sessions.
- `models.py`: SQLAlchemy mapping for the students table.
- `init.sql`: table definition for a fresh PostgreSQL database.
- `tests/test_api.py`: repeatable API and database integration tests.
- `postman/`: saved manual requests, using port 8000 by default. Change the
  request URLs to port 8001 when testing the Docker API.
- `practice.py` and `connection_check.py`: earlier learning exercises, not server
  startup commands. `connection_check.py` currently deletes student ID 3 when run.

Copy `.env.example` to `.env` for a fresh setup and replace the placeholder
password locally. `.env` is private; `.env.example` contains placeholders only.

## Scope and delivery

This is a local learning project with one students table. IDs are primary keys.
There are no foreign keys because no second table is referenced; a foreign key
would enforce a relationship to a row in another table if the scope expanded.

PUT requires all editable fields. Unknown request fields are ignored by Pydantic's
default behavior. Email format validation does not prove mailbox ownership.
Concurrent duplicate IDs are handled by the PostgreSQL primary-key constraint
and translated into HTTP 409. Other unexpected database failures remain server
errors rather than being mislabeled as duplicates.

The Docker setup is intended for local use. Public hosting, authentication,
HTTPS, and production operations have not been configured or verified.

For future changes, a basic branch workflow is:

```powershell
git switch -c codex/my-change
# Edit files and run the test suite.
git add <changed-files>
git commit -m "Describe the change"
git push -u origin codex/my-change
```

Then open a pull request on GitHub to review and merge the branch into `main`.
