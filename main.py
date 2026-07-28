from fastapi import FastAPI

from database.database import Base, engine
from routes.document_routes import router as document_router
from routes.search_routes import router as search_router
from routes.chat_routes import router as chat_router
from routes.analysis_routes import router as analysis_router
from routes.analytics_routes import router as analytics_router
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AI Research & Knowledge Assistant",
    description="Backend API for document intelligence, semantic search, RAG and document classification.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(document_router)
app.include_router(search_router)
app.include_router(chat_router)
app.include_router(analysis_router)
app.include_router(
    analytics_router
)

@app.get("/")
def root():
    return {
        "message": "AI Research & Knowledge Assistant API",
        "status": "running"
    }


@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "AI Research & Knowledge Assistant"
    }

