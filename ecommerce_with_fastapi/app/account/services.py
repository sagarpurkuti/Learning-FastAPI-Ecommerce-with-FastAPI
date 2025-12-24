from app.account.models import User, RefreshToken
from app.account.utils import (
    create_email_verification_token,
    create_password_reset_token,
    get_user_by_email,
    hash_password,
    verify_email_token_and_get_user_id,
    verify_password,
    create_access_token,
    create_refresh_token,
)
from app.account.schemas import (
    UserCreate,
    UserLogin,
    PasswordResetEmailSend,
    PasswordResetRequest,
    PasswordChangeRequest,
)

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta, timezone

async def create_user(session: AsyncSession, user: UserCreate):
    stmt = select(User).where(User.email == user.email)
    result = await session.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

    new_user = User(name=user.name, email=user.email, hashed_password=hash_password(user.password))

    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user

async def authenticate_user(session: AsyncSession, user_login: UserLogin):
    stmt = select(User).where(User.email == user_login.email)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        return None
    
    if not verify_password(user_login.password, user.hashed_password):
        return None
    
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is inactive")
    
    return user

async def email_verification_send(user: User):
    token = create_email_verification_token(user.id)
    link = f"http://localhost:8000/account/verify?token={token}"
    print(f"verification link: {link}")
    return {"msg": "verification link sent to email"}


async def verify_email_token(session: AsyncSession, token: str):
    user_id = verify_email_token_and_get_user_id(token, "verify_email")

    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    user.is_verified = True
    await session.commit()
    await session.refresh(user)
    return user


async def password_reset_email_send(session: AsyncSession, data: PasswordResetEmailSend):
    user = await get_user_by_email(session, data.email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    token = create_password_reset_token(user.id)
    link = f"http://localhost:8000/account/reset-password?token={token}"
    print(f"password reset link: {link}")
    return {"msg": "password reset link sent to email"}


async def verify_password_reset_token(session: AsyncSession, data: PasswordResetRequest):
    user_id = verify_email_token_and_get_user_id(data.token, "reset_password")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    user.hashed_password = hash_password(data.new_password)
    await session.commit()
    await session.refresh(user)
    return user


async def change_password(session: AsyncSession, user: User, data: PasswordChangeRequest):
    if not verify_password(data.current_password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Current password is incorrect")
    
    user.hashed_password = hash_password(data.new_password)
    await session.commit()
    await session.refresh(user)
    return {"msg": "Password changed successfully"}


async def create_tokens_for_user(user: User) -> dict:
    """Create access and refresh tokens for a user."""
    access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    # Store refresh token in database
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    refresh_token_obj = RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=expires_at
    )
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "refresh_token_obj": refresh_token_obj
    }