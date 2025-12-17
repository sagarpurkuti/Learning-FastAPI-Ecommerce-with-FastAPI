from fastapi import APIRouter

router = APIRouter()


@router.get("/login")
async def login():
    return {"msg":"login successful"}


@router.get("/register")
async def register():
    return {"msg":"register successful"}