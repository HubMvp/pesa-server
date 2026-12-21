from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(title="Pesa Server", version="0.1.0", docs_url=None, redoc_url=None)

@app.get("/health/live")
def live():
    return {"status": "alive", "control_enabled": False}

@app.get("/health/ready")
def ready():
    # Keep readiness closed until S0/S1 implement dependency checks.
    return JSONResponse(status_code=503, content={"status": "not_ready",
                        "reason": "database_and_broker_not_configured"})
