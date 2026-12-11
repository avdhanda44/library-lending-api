
# Library Lending API

A FastAPI backend for adding books, searching the catalog, and borrowing and returning copies. PostgreSQL stores books and loans between API restarts.

## Local setup

You’ll need `uv` and Docker. FastAPI runs on your Mac, and PostgreSQL runs in Docker.

1. Install the Python dependencies:

   ```bash
   uv sync
   ```
2. If you already have the `library-postgres` container, start it with `docker start library-postgres`. For a fresh setup, create it with:

   ```bash
   docker run --detach \
     --name library-postgres \
     --publish 127.0.0.1:5433:5432 \
     --env POSTGRES_USER=library_user \
     --env POSTGRES_PASSWORD=library_local_password \
     --env POSTGRES_DB=library_db \
     --volume library-postgres-data:/var/lib/postgresql/data \
     postgres:16
   ```
3. In the same terminal, set the database URL, create the tables, and start the API:

   ```bash
   export DATABASE_URL='postgresql+psycopg://library_user:library_local_password@127.0.0.1:5433/library_db'
   uv run python -c 'from database import engine; from models import Base; Base.metadata.create_all(engine)'
   uv run uvicorn main:app --reload
   ```

   The password above is an example for local development.

## Postman demo

Use `http://127.0.0.1:8000` as the base URL. For POST requests, choose **Body → raw → JSON**.

| Step | Request                   | Body                                                                  | Expected result                           |
| ---- | ------------------------- | --------------------------------------------------------------------- | ----------------------------------------- |
| 1    | `POST /books`           | `{"title":"The Hobbit","author":"J.R.R. Tolkien","total_copies":1}` | `201`. Copy the book `id`.            |
| 2    | `POST /loans`           | `{"book_id":1,"borrower_name":"Maya"}`                              | `201`. Copy the loan `id`.            |
| 3    | `POST /loans`           | `{"book_id":1,"borrower_name":"Ram"}`                               | `409` with `No copies available`.     |
| 4    | `PATCH /loans/1/return` | Empty                                                                 | `200` with a filled-in `return_date`. |
| 5    | `POST /loans`           | `{"book_id":1,"borrower_name":"Ram"}`                               | `201` with a new loan ID.               |

In steps 2, 3, and 5, replace `book_id: 1` with the book ID from step 1. In step 4, replace the `1` in the path with the loan ID from step 2.

To search the catalog, try `GET /books?title=hobbit` or `GET /books?author=tolkien`.

## Automated tests

Create the test database once, then use it to create the tables and run the tests:

```bash
docker exec library-postgres createdb -U library_user library_test_db
export DATABASE_URL='postgresql+psycopg://library_user:library_local_password@127.0.0.1:5433/library_test_db'
uv run python -c 'from database import engine; from models import Base; Base.metadata.create_all(engine)'
uv run pytest
```

## How borrowing works

An active loan has an empty return date. When someone borrows a book, the service locks that book’s row in PostgreSQL while it counts active loans and saves the new loan. This keeps two requests from borrowing the same last copy.
