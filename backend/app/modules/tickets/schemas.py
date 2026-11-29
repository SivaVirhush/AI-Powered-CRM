from typing import Literal

from pydantic import PositiveInt

from app.core.data import Input, LongText, Text


TicketStatus = Literal["open", "in_progress", "waiting_for_customer", "escalated", "resolved", "closed"]
Priority = Literal["low", "normal", "high", "urgent"]


class TicketInput(Input):
    title: Text
    description: LongText
    customer_id: PositiveInt
    assignee_id: PositiveInt | None = None
    status: TicketStatus = "open"
    priority: Priority = "normal"


class CommentInput(Input):
    body: LongText
