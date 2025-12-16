from fastapi import FastAPI
from app.product.routers import router as product_router
app = FastAPI()

@app.get("/")
async def home():
    return {"msg":"Welcome Home"}

@app.get("/contact")
async def contact():
    return {"msg":"This is contact"}