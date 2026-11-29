from typing import Annotated

from pydantic import EmailStr, StringConstraints

from app.core.data import Input, Text
from app.core.security import Role


class EmployeeInput(Input):
    name: Text
    email: EmailStr
    role: Role
    active: bool = True
    password: Annotated[str, StringConstraints(min_length=12, max_length=128)] | None = None
