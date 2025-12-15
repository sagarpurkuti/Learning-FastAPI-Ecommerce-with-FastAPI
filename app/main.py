from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def home():
    return {"msg":"Welcome Home"}

@app.get("/contact")
async def contact():
    return {"msg":"This is contact"}