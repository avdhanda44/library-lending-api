from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Book
from schemas import BookCreate


def add_book(book_data: BookCreate) -> Book:
    book = Book(
        title=book_data.title,
        author=book_data.author,
        total_copies=book_data.total_copies,
    )

    with Session(engine) as session:
        session.add(book)
        session.commit()
        session.refresh(book)

    return book

def list_books(title: str | None = None, author: str | None = None) -> list[Book]:
    query = select(Book).order_by(Book.id)

    if title:
        query = query.where(Book.title.icontains(title, autoescape=True))

    if author:
        query = query.where(Book.author.icontains(author, autoescape=True))

    with Session(engine) as session:
        return list(session.scalars(query))