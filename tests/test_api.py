"""API integration tests using an isolated, temporary PostgreSQL schema."""

import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from uuid import uuid4

from fastapi.testclient import TestClient
from psycopg.errors import UniqueViolation
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema, DropSchema

from database import engine, get_session
from main import app
from models import Student


class StudentAPITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Session(engine) as session:
            cls.original_students = session.execute(
                select(Student.__table__).order_by(Student.id)
            ).all()
        cls.schema = "campusdiaries_test_" + uuid4().hex
        cls.test_engine = engine.execution_options(
            schema_translate_map={None: cls.schema}
        )
        cls.addClassCleanup(cls.remove_schema)
        with engine.begin() as connection:
            connection.execute(CreateSchema(cls.schema))
            connection.exec_driver_sql(f'SET LOCAL search_path TO "{cls.schema}"')
            connection.exec_driver_sql(
                (Path(__file__).resolve().parents[1] / "init.sql").read_text(
                    encoding="utf-8-sig"
                )
            )

    @classmethod
    def remove_schema(cls):
        # Only the schema created by this test class is removed.
        with engine.begin() as connection:
            connection.execute(DropSchema(cls.schema, cascade=True, if_exists=True))
        with Session(engine) as session:
            current_students = session.execute(
                select(Student.__table__).order_by(Student.id)
            ).all()
        if current_students != cls.original_students:
            raise AssertionError("Application student data changed during the tests")

    def setUp(self):
        with Session(self.test_engine) as session:
            session.execute(delete(Student))
            session.commit()

        def test_session():
            with Session(self.test_engine) as session:
                yield session

        app.dependency_overrides[get_session] = test_session
        self.addCleanup(app.dependency_overrides.pop, get_session, None)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.student = {
            "id": 1,
            "name": "Asha",
            "email": "asha@example.com",
            "department": "CSE",
            "age": 20,
        }

    def test_crud_and_committed_values(self):
        response = self.client.post("/students", json=self.student)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), self.student)
        with Session(self.test_engine) as session:
            self.assertEqual(session.get(Student, 1).name, "Asha")
        self.assertEqual(self.client.get("/students/1").json(), self.student)
        self.assertEqual(self.client.get("/students").json(), [self.student])

        updates = {key: value for key, value in self.student.items() if key != "id"}
        updates.update(department="ECE", age=21)
        response = self.client.put("/students/1", json=updates)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"id": 1, **updates})
        with Session(self.test_engine) as session:
            stored = session.get(Student, 1)
            self.assertEqual((stored.department, stored.age), ("ECE", 21))

        response = self.client.delete("/students/1")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        with Session(self.test_engine) as session:
            self.assertIsNone(session.get(Student, 1))
        self.assertEqual(self.client.get("/students/1").status_code, 404)

    def test_filter_and_id_order(self):
        self.assertEqual(self.client.get("/students").json(), [])
        for student_id, department in [(3, "CSE"), (1, "ECE"), (2, "CSE")]:
            response = self.client.post(
                "/students", json={**self.student, "id": student_id, "department": department}
            )
            self.assertEqual(response.status_code, 201)
        self.assertEqual(
            [row["id"] for row in self.client.get("/students").json()], [1, 2, 3]
        )
        response = self.client.get("/students", params={"department": "CSE"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([row["id"] for row in response.json()], [2, 3])
        for department in ("cse", "NONEXISTENT"):
            response = self.client.get("/students", params={"department": department})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), [])

    def test_normal_duplicate(self):
        self.assertEqual(self.client.post("/students", json=self.student).status_code, 201)
        response = self.client.post("/students", json=self.student)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"detail": "Student with this ID already exists"})

    def test_concurrent_duplicate_after_both_prechecks(self):
        barrier = Barrier(2, timeout=15)
        missing_checks = []
        database_conflicts = []

        class ConcurrentSession(Session):
            def get(session, entity, ident, *args, **kwargs):
                result = super().get(entity, ident, *args, **kwargs)
                if entity is Student and ident == 1:
                    missing_checks.append(result is None)
                    barrier.wait()
                return result

            def commit(session):
                try:
                    return super().commit()
                except IntegrityError as exc:
                    database_conflicts.append(isinstance(exc.orig, UniqueViolation))
                    raise

        def concurrent_session():
            with ConcurrentSession(self.test_engine) as session:
                yield session

        def create(_):
            with TestClient(app) as client:
                response = client.post("/students", json=self.student)
                return response.status_code, response.json()

        app.dependency_overrides[get_session] = concurrent_session
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(create, range(2)))
        self.assertEqual(missing_checks, [True, True])
        self.assertEqual(database_conflicts, [True])
        self.assertEqual(sorted(status for status, _ in responses), [201, 409])
        self.assertEqual(
            next(body for status, body in responses if status == 409),
            {"detail": "Student with this ID already exists"},
        )
        with Session(self.test_engine) as session:
            self.assertEqual(len(session.scalars(select(Student)).all()), 1)

    def test_invalid_create_and_update_leave_data_unchanged(self):
        invalid_values = [
            ("name", ""), ("name", " \t "),
            ("department", ""), ("department", " \t "),
            ("email", "string"), ("email", ""), ("email", "   "),
            ("age", 0), ("age", -1), ("age", "invalid"),
        ]
        for field, value in invalid_values:
            with self.subTest(operation="create", field=field, value=value):
                response = self.client.post("/students", json={**self.student, field: value})
                self.assertEqual(response.status_code, 422)
        missing_name = {key: value for key, value in self.student.items() if key != "name"}
        self.assertEqual(self.client.post("/students", json=missing_name).status_code, 422)
        self.assertEqual(self.client.get("/students").json(), [])
        self.assertEqual(self.client.post("/students", json=self.student).status_code, 201)
        updates = {key: value for key, value in self.student.items() if key != "id"}
        for field, value in invalid_values:
            with self.subTest(operation="update", field=field, value=value):
                response = self.client.put("/students/1", json={**updates, field: value})
                self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get("/students/1").json(), self.student)

    def test_whitespace_is_trimmed_before_storage(self):
        response = self.client.post(
            "/students", json={**self.student, "name": "  Asha  ", "department": " CSE "}
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), self.student)
        updates = {key: value for key, value in self.student.items() if key != "id"}
        response = self.client.put(
            "/students/1", json={**updates, "name": " Asha ", "department": " ECE "}
        )
        self.assertEqual(response.status_code, 200)
        with Session(self.test_engine) as session:
            stored = session.get(Student, 1)
            self.assertEqual((stored.name, stored.department), ("Asha", "ECE"))

    def test_missing_students_and_invalid_path(self):
        updates = {key: value for key, value in self.student.items() if key != "id"}
        for method in ("GET", "PUT", "DELETE"):
            response = self.client.request(
                method, "/students/999", json=updates if method == "PUT" else None
            )
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.json(), {"detail": "Student not found"})
        self.assertEqual(self.client.get("/students/not-an-integer").status_code, 422)

    def test_database_age_constraint(self):
        with Session(self.test_engine) as session:
            session.add(Student(**{**self.student, "age": 0}))
            with self.assertRaises(IntegrityError):
                session.commit()
            session.rollback()

    def test_openapi_response_models(self):
        schema = self.client.get("/openapi.json").json()
        self.assertEqual(set(schema["components"]["schemas"]["StudentRead"]["properties"]), set(self.student))
        for route, method, status in [
            ("/students", "post", "201"),
            ("/students/{student_id}", "get", "200"),
            ("/students/{student_id}", "put", "200"),
        ]:
            output = schema["paths"][route][method]["responses"][status]["content"]["application/json"]["schema"]
            self.assertEqual(output["$ref"], "#/components/schemas/StudentRead")


if __name__ == "__main__":
    unittest.main()
