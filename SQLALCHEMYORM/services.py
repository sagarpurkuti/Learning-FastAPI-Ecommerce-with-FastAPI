from models import User
from db import SessionLocal
from sqlalchemy import select


# insert data
def create_user(name, email):
    with SessionLocal() as session:
        user = User(name=name, email=email)
        session.add(user)
        session.commit()


#fetch single data
def get_single_user(user_id : int):
    with SessionLocal() as session:
        user = session.get(User, user_id)
        return user

# fetch all users
def get_all_users():
    with SessionLocal() as session:
        # users = session.query(User).all()
        stmt = select(User)
        users = session.scalars(stmt).all()

        return users


#update data
def update_user_email(user_id : int, new_email : str):
    with SessionLocal() as session:
        user = session.get(User, user_id)
        if user:
            user.email = new_email
            session.commit()
        return user

# Delete data
def delete_user(user_id : int):
    with SessionLocal() as session:
        user = session.get(User, user_id)
        if user:
            session.delete(user)
            session.commit()
        return user