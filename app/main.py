from contextlib import asynccontextmanager
from app.api.documents import router as documents_router
from fastapi import FastAPI
from app.api.search import router as search_router
from app.database.connection import Base, engine
from app.models.document import Document
from app.api.hybrid_search import router as hybrid_search_router
from app.api.rag import router as rag_router
from app.api.agent_chat import router as agent_chat_router
from app.api.auth import router as auth_router
from app.api.secure_demo import router as secure_router
from app.models.document_permission import DocumentPermission
from app.models.audit_log import AuditLog
from app.models.approval_request import ApprovalRequest
from app.api.approvals import router as approvals_router
from app.api.permissions import router as permissions_router
from app.api.agent_approvals import router as agent_approvals_router
from app.api.audit import router as audit_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="PharmaMind AI",
    description="Enterprise Pharmaceutical Research Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan
)
app.include_router(documents_router)
app.include_router(search_router)
app.include_router(hybrid_search_router)
app.include_router(rag_router)
app.include_router(agent_chat_router)
app.include_router(auth_router)
app.include_router(secure_router)
app.include_router(approvals_router)
app.include_router(permissions_router)
app.include_router(agent_approvals_router)
app.include_router(audit_router)
app.include_router(agent_approvals_router)
@app.get("/")
def home():
    return {
        "message": "Welcome to PharmaMind AI",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {
        "application": "PharmaMind AI",
        "status": "healthy"
    }