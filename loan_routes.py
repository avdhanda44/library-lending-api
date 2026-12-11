from fastapi import APIRouter, HTTPException

from loan_service import (
    BookNotFoundError,
    LoanAlreadyReturnedError,
    LoanNotFoundError,
    NoCopiesAvailableError,
    borrow_book,
    return_loan,
)
from schemas import LoanCreate

router = APIRouter()


@router.post("/loans", status_code=201)
def create_loan(loan_data: LoanCreate):
    try:
        loan = borrow_book(loan_data)
    except BookNotFoundError:
        raise HTTPException(status_code=404, detail="Book not found")
    except NoCopiesAvailableError:
        raise HTTPException(status_code=409, detail="No copies available")

    return {
        "id": loan.id,
        "book_id": loan.book_id,
        "borrower_name": loan.borrower_name,
        "borrowed_date": loan.borrowed_date,
        "return_date": loan.return_date,
    }

@router.patch("/loans/{loan_id}/return", status_code=200)
def return_book(loan_id: int):
    try:
        loan = return_loan(loan_id)
    except LoanNotFoundError:
        raise HTTPException(status_code=404, detail="Loan not found")
    except LoanAlreadyReturnedError:
        raise HTTPException(status_code=409, detail="Loan already returned")

    return {
        "id": loan.id,
        "book_id": loan.book_id,
        "borrower_name": loan.borrower_name,
        "borrowed_date": loan.borrowed_date,
        "return_date": loan.return_date,
    }