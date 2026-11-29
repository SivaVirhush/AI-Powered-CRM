from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.database import models
from app.modules.ai.customer_support.router import router as ai_support
from app.modules.ai.investigation.router import router as ai_investigation
from app.modules.ai.lead_qualification.router import router as ai_leads
from app.modules.ai.sentiment_churn.router import router as ai_sentiment
from app.modules.authentication.router import router as auth
from app.modules.customers.router import router as customers
from app.modules.employees.router import router as employees
from app.modules.leads.router import router as leads
from app.modules.system.router import router as system
from app.modules.tasks.router import router as tasks
from app.modules.tickets.router import router as tickets


app = FastAPI(title="AI Powered CRM", version="1.0.0")
for router in (auth, employees, customers, leads, tasks, tickets, system,
               ai_support, ai_investigation, ai_leads, ai_sentiment):
    app.include_router(router, prefix="/api")


@app.exception_handler(IntegrityError)
async def integrity_error(request: Request, error: IntegrityError):
    if getattr(error.orig, "sqlstate", None) == "23505" or (
        getattr(error.orig, "sqlite_errorname", None) in ("SQLITE_CONSTRAINT_UNIQUE", "SQLITE_CONSTRAINT_PRIMARYKEY")
    ):
        return JSONResponse({"detail": "A record with this email or identifier already exists."}, status_code=409)
    return JSONResponse({"detail": "The change conflicts with related CRM data."}, status_code=409)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError):
    # Exclude submitted field values, which can contain credentials or private notes.
    return JSONResponse({"detail": [
        {"loc": entry["loc"], "msg": entry["msg"], "type": entry["type"]}
        for entry in error.errors()
    ]}, status_code=422)


@app.get("/api/health", tags=["Service"])
def health():
    return {"status": "ok"}
