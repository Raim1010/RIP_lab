from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from schemas.user import UserCreate, UserLogin, Token
from database.models import UserOrm
from database.engine import get_session

import hashlib

router = APIRouter(prefix="/auth", tags=["Auth"])


def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()


@router.post("/register", response_model=Token)
async def register(data: UserCreate, session: AsyncSession = Depends(get_session)):
    if data.password != data.password_repeat:
        raise HTTPException(status_code=400, detail="Пароли не совпадают")

    result = await session.execute(select(UserOrm).where(UserOrm.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    new_user = UserOrm(email=data.email, hashed_password=hash_password(data.password))
    session.add(new_user)
    await session.commit()

    return {"access_token": new_user.email, "token_type": "bearer", "user_email": new_user.email}


@router.post("/login", response_model=Token)
async def login(data: UserLogin, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(UserOrm).where(UserOrm.email == data.email))
    user = result.scalar_one_or_none()

    if not user or user.hashed_password != hash_password(data.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверные учетные данные")

    return {"access_token": user.email, "token_type": "bearer", "user_email": user.email}