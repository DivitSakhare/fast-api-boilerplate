from fastapi import FastAPI

from app.routes.auth import router as auth_router

app = FastAPI(title="Simple FastAPI JWT Boilerplate")

app.include_router(auth_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}