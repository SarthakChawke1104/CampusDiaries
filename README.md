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