from fastapi import APIRouter, HTTPException, status, Depends, Response
from app.account.models import User
from app.account.deps import get_current_user, require_admin
from app.account.schemas import (
    UserCreate,
    UserLogin,
    UserOut,
    TokenResponse,
    MessageResponse,
    PasswordResetEmailSend,
    PasswordResetRequest,
    PasswordChangeRequest,
)
from app.account.services import (
    create_user,
    authenticate_user,
    email_verification_send,
    verify_email_token,
    password_reset_email_send,
    verify_password_reset_token,
    change_password,
    create_tokens_for_user,
)
from app.db.config import SessionDep
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.account.models import RefreshToken
from datetime import datetime, timezone

router = APIRouter(prefix="/account", tags=["Account"])


@router.post("/register", response_model=UserOut)
async def register(session: SessionDep, user: UserCreate):
    new_user = await create_user(session, user)
    # Send verification email
    await email_verification_send(new_user)
    return new_user


@router.post("/login", response_model=TokenResponse)
async def login(session: SessionDep, user_login: UserLogin, response: Response):
    user = await authenticate_user(session, user_login)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    tokens = await create_tokens_for_user(user)
    session.add(tokens["refresh_token_obj"])
    await session.commit()
    
    # Set access token as HTTP-only cookie
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        secure=False,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=30 * 60  # 30 minutes
    )
    
    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": "bearer"
    }


@router.post("/verify", response_model=MessageResponse)
async def verify_email(session: SessionDep, token: str):
    user = await verify_email_token(session, token)
    return {"msg": "Email verified successfully"}


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(session: SessionDep, user: User = Depends(get_current_user)):
    if user.is_verified:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already verified")
    return await email_verification_send(user)


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(session: SessionDep, data: PasswordResetEmailSend):
    return await password_reset_email_send(session, data)


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(session: SessionDep, data: PasswordResetRequest):
    await verify_password_reset_token(session, data)
    return {"msg": "Password reset successfully"}


@router.post("/change-password", response_model=MessageResponse)
async def change_password_endpoint(
    session: SessionDep,
    data: PasswordChangeRequest,
    user: User = Depends(get_current_user)
):
    return await change_password(session, user, data)


@router.get("/me", response_model=UserOut)
async def get_current_user_info(user: User = Depends(get_current_user)):
    return user


@router.post("/logout", response_model=MessageResponse)
async def logout(session: SessionDep, response: Response, user: User = Depends(get_current_user)):
    # Revoke refresh tokens
    stmt = select(RefreshToken).where(
        RefreshToken.user_id == user.id,
        RefreshToken.revoked_at.is_(None)
    )
    result = await session.execute(stmt)
    tokens = result.scalars().all()
    
    for token in tokens:
        token.revoked_at = datetime.now(timezone.utc)
    
    await session.commit()
    
    # Clear access token cookie
    response.delete_cookie(key="access_token")
    
    return {"msg": "Logged out successfully"}


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(session: SessionDep, refresh_token: str, response: Response):
    from app.account.utils import decode_token
    
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    
    # Check if refresh token exists and is not revoked
    stmt = select(RefreshToken).where(
        RefreshToken.token == refresh_token,
        RefreshToken.user_id == int(user_id),
        RefreshToken.revoked_at.is_(None)
    )
    result = await session.execute(stmt)
    token_obj = result.scalar_one_or_none()
    
    if not token_obj or token_obj.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired or revoked")
    
    # Get user
    stmt = select(User).where(User.id == int(user_id))
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")
    
    # Revoke old refresh token
    token_obj.revoked_at = datetime.now(timezone.utc)
    
    # Create new tokens
    tokens = await create_tokens_for_user(user)
    session.add(tokens["refresh_token_obj"])
    await session.commit()
    
    # Set new access token cookie
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=30 * 60
    )
    
    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": "bearer"
    }
