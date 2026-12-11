from fastapi import FastAPI

from book_routes import router as books_router
from loan_routes import router as loans_router

app = FastAPI()
app.include_router(books_router)
app.include_router(loans_router)

@app.get("/")
def read_root():
    return {
        "Message": "Library Lending API is running"
    }
