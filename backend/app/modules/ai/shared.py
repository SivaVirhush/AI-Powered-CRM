from typing import Literal

from pydantic import BaseModel


class IntegrationStatus(BaseModel):
    key: str
    title: str
    description: str
    status: Literal["planned"] = "planned"
    reserved_sections: tuple[str, ...]
