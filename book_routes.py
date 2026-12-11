from fastapi import APIRouter

from book_service import add_book, list_books
from schemas import BookCreate

router = APIRouter()


@router.post("/books", status_code=201)
def create_book(book_data: BookCreate):
    book = add_book(book_data)
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "total_copies": book.total_copies,
    }

@router.get("/books")
def get_books(title: str | None = None, author: str | None = None):
    books = list_books(title=title, author=author)
    return [
        {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "total_copies": book.total_copies,
        }
        for book in books
    ]
