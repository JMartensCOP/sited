"""FastAPI server application."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .api.router import router as api_router

app = FastAPI(
    title="Certificator Server",
    description="Hardware certification management server",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8443)

