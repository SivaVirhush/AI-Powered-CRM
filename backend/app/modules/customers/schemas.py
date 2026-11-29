from typing import Annotated, Literal

from pydantic import EmailStr, StringConstraints

from app.core.data import Input, LongText, Text


CustomerStatus = Literal["active", "prospect", "inactive"]


class CustomerInput(Input):
    name: Text
    company: Text | None = None
    email: EmailStr
    phone: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)] | None = None
    status: CustomerStatus = "prospect"


class NoteInput(Input):
    body: LongText
