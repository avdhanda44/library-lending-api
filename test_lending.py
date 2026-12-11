from fastapi.testclient import TestClient
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from database import engine
from main import app


def test_borrow_return_and_borrow_again():
    assert engine.url.database == "library_test_db"

    with TestClient(app) as client:
        response = client.post(
            "/books",
            json={"title": "Test Book", "author": "Test Author", "total_copies": 1},
        )
        assert response.status_code == 201
        book_id = response.json()["id"]

        response = client.post(
            "/loans", json={"book_id": book_id, "borrower_name": "Maya"}
        )
        assert response.status_code == 201
        loan_id = response.json()["id"]

        response = client.post(
            "/loans", json={"book_id": book_id, "borrower_name": "Ram"}
        )
        assert response.status_code == 409

        response = client.patch(f"/loans/{loan_id}/return")
        assert response.status_code == 200
        assert response.json()["return_date"] is not None

        response = client.post(
            "/loans", json={"book_id": book_id, "borrower_name": "Ram"}
        )
        assert response.status_code == 201

def test_only_one_request_can_borrow_the_last_copy():
    assert engine.url.database == "library_test_db"

    with TestClient(app) as client:
        response = client.post(
            "/books",
            json={"title": "Last Copy", "author": "Test Author", "total_copies": 1},
        )
        assert response.status_code == 201
        book_id = response.json()["id"]

    start = Barrier(2)

    def try_borrow(name: str) -> int:
        with TestClient(app) as client:
            start.wait(timeout=5)
            response = client.post(
                "/loans", json={"book_id": book_id, "borrower_name": name}
            )
            return response.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(try_borrow, ["Maya", "Ram"]))

    assert sorted(statuses) == [201, 409]