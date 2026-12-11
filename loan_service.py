from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import engine
from models import Book, Loan
from schemas import LoanCreate


class BookNotFoundError(Exception):
    pass


class NoCopiesAvailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class LoanAlreadyReturnedError(Exception):
    pass


def borrow_book(loan_data: LoanCreate) -> Loan:
    with Session(engine, expire_on_commit=False) as session, session.begin():
        book = session.get(Book, loan_data.book_id, with_for_update=True)
        if book is None:
            raise BookNotFoundError

        active_loan_count = session.execute(
            select(func.count())
            .select_from(Loan)
            .where(
                Loan.book_id == book.id,
                Loan.return_date.is_(None),
            )
        ).scalar_one()

        if active_loan_count >= book.total_copies:
            raise NoCopiesAvailableError

        loan = Loan(
            book_id=book.id,
            borrower_name=loan_data.borrower_name,
            borrowed_date=date.today(),
            return_date=None,
        )
        session.add(loan)

    return loan


def return_loan(loan_id: int) -> Loan:
    with Session(engine, expire_on_commit=False) as session, session.begin():
        loan = session.get(Loan, loan_id, with_for_update=True)

        if loan is None:
            raise LoanNotFoundError

        if loan.return_date is not None:
            raise LoanAlreadyReturnedError

        loan.return_date = date.today()

    return loan