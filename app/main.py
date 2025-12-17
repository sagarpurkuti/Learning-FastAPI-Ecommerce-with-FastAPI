from fastapi import FastAPI, status
from app.product.routers import router as product_router
from fastapi import Depends
from app.deps import get_token

from pydantic import BaseModel


from app.account.router import router as account_routers
app = FastAPI()



@app.get("/")
async def home():
    return {"msg":"Welcome Home"}


app.include_router(account_routers)


@app.get("/contact")
async def contact():
    return {"msg":"This is contact"}

@app.get("/profile")
async def profile(token: str = Depends(get_token)):
    return {"msg":f"welcome to profile: {token}"}



# START hide password in response data
class UserInDB(BaseModel):
    id : int
    name: str
    email: str
    password: str

class UserOut(BaseModel):
    id : int
    name: str
    email: str

fake_user = UserInDB(id=1, name="John Doe", email="john.doe@example.com", password="123456")


@app.get("/user", response_model=UserOut)
async def get_user():
    return fake_user
# END hide password in response data



# START Understanding ResponseStatus Code

class User(BaseModel):
    username: str
    email: str

@app.post("/user", status_code=status.HTTP_201_CREATED)
async def create_user(user: User):
    return {"msg": "User created successfully", "user": user}
# END Understanding ResponseStatus Code