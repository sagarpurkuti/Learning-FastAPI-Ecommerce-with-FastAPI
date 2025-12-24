from fastapi import FastAPI
from app.account.routers import router as account_router

app = FastAPI(
    title="Ecommerce API",
    description="Ecommerce API with FastAPI",
    version="1.0.0"
)

# Include routers
app.include_router(account_router)

@app.get("/")
async def root():
    return {"message": "Welcome to Ecommerce API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
