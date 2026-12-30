from fastapi import FastAPI

from app.config import settings
from app.routers.analytics import router as analytics_router
from app.routers.auth import router as auth_router
from app.routers.categories import router as category_router
from app.routers.transactions import router as transaction_router

app = FastAPI(title=settings.app_name, debug=settings.debug)
app.include_router(auth_router)
app.include_router(category_router)
app.include_router(transaction_router)
app.include_router(analytics_router)


@app.get("/health")
def health():
    return {"status": "ok"}
