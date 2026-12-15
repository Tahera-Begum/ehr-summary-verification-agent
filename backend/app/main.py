from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import health_routes, patient_routes, rag_routes, summary_routes, verify_routes, summary_verify_routes

app = FastAPI(
    title="EHR AI Agent Backend",
    description="Backend for MIMIC-IV longitudinal EHR summarization and verification agent",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # fine for development; tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_routes.router)
app.include_router(patient_routes.router)
app.include_router(rag_routes.router)
app.include_router(summary_routes.router)
app.include_router(verify_routes.router)
app.include_router(summary_verify_routes.router)


@app.get("/")
def root():
    return {
        "message": "EHR AI Agent API is running",
        "docs": "/docs"
    }