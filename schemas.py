from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class BookCreate(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    author: str
    total_copies: int = Field(gt=0, strict=True)

class LoanCreate(BaseModel):
    book_id: int = Field(strict=True)
    borrower_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]