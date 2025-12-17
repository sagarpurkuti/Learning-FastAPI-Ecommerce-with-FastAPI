from fastapi import FastAPI
from app.product.routers import router as product_router
from fastapi import Depends
from app.deps import get_token

app = FastAPI()

@app.get("/")
async def home():
    return {"msg":"Welcome Home"}

@app.get("/contact")
async def contact():
    return {"msg":"This is contact"}

@app.get("/profile")
async def profile(token: str = Depends(get_token)):
    return {"msg":f"welcome to profile: {token}"}