from typing import Literal
from pydantic import PositiveInt

from app.core.data import Input, LongText, Text


Stage = Literal["new", "contacted", "qualified", "proposal", "negotiation", "converted", "lost"]
Temperature = Literal["hot", "warm", "cold"]


class LeadInput(Input):
    title: Text
    customer_id: PositiveInt
    assignee_id: PositiveInt | None = None
    stage: Stage = "new"
    temperature: Temperature = "warm"
    description: LongText | None = None


class StageInput(Input):
    stage: Stage
