from fastapi import FastAPI

app = FastAPI(
    title="PharmaMind AI",
    description="Enterprise Pharmaceutical Research Intelligence Platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to PharmaMind AI",
        "status": "Application is running"
    }


@app.get("/health")
def health_cheak():
    return {
        "application": "PharmaMind AI",
        "status": "healthy"
    }