from datetime import date
from typing import Literal

from pydantic import PositiveInt

from app.core.data import Input, LongText, Text


TaskStatus = Literal["pending", "in_progress", "completed"]


class TaskInput(Input):
    title: Text
    description: LongText | None = None
    lead_id: PositiveInt | None = None
    assignee_id: PositiveInt | None = None
    due_date: date
    status: TaskStatus = "pending"
