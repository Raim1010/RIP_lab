from typing import List
from fastapi import APIRouter, Depends, Form, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.engine import get_session
from database.models import CarOrm, UserOrm
from logic.repository import CarRepository
from schemas.car import Car, CarCreate, CarUpdate

router = APIRouter(
    prefix="/cars",
    tags=["Cars"]
    # Опционально: можно добавить dependencies=[Depends(get_current_user)] сюда,
    # чтобы защитить все маршруты сразу, если они все требуют авторизации.
)


# Зависимость для получения текущего авторизованного пользователя
async def get_current_user(authorization: str = Header(None), session: AsyncSession = Depends(get_session)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")

    # Предполагаем, что токен - это email пользователя
    token = authorization.split(" ")[1]
    result = await session.execute(select(UserOrm).where(UserOrm.email == token))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return user


@router.get("", response_model=List[Car])
async def get_all_cars(
        user: UserOrm = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    # ИЗМЕНЕНИЕ: Вызов репозитория с фильтрацией по user.id
    # Требуется, чтобы в CarRepository.get_all была логика:
    # query = select(CarOrm).where(CarOrm.user_id == user_id)
    cars = await CarRepository.get_all(session, user_id=user.id)
    return cars


@router.get("/{car_id}", response_model=Car)
async def get_car_by_id(
        car_id: int,
        user: UserOrm = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    car = await CarRepository.get_by_id(session, car_id)
    # ПРОВЕРКА ВЛАДЕНИЯ
    if not car or car.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Car with id {car_id} not found or access denied"
        )
    return car


@router.post("", response_model=Car, status_code=status.HTTP_201_CREATED)
async def create_car(
        brand: str = Form(...),
        model: str = Form(...),
        year: int = Form(...),
        price: float = Form(...),
        user: UserOrm = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    # Логика создания остается в контроллере (ORM-операция) с привязкой к user_id
    new_car = CarOrm(brand=brand, model=model, year=year, price=price, user_id=user.id)
    session.add(new_car)
    await session.commit()
    await session.refresh(new_car)
    return new_car


@router.put("/{car_id}", response_model=Car)
async def update_car(
        car_id: int,
        car_data: CarUpdate,
        user: UserOrm = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    # ПРОВЕРКА ВЛАДЕНИЯ перед обновлением
    car = await CarRepository.get_by_id(session, car_id)
    if not car or car.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Access denied or Car not found")

    update_data = car_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    # ИЗМЕНЕНИЕ: Передача user_id в CarRepository.update (для соответствия сигнатуре)
    updated_car = await CarRepository.update(session, car_id, update_data, user_id=user.id)
    return updated_car


@router.delete("/{car_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_car(
        car_id: int,
        user: UserOrm = Depends(get_current_user),
        session: AsyncSession = Depends(get_session)
):
    # ПРОВЕРКА ВЛАДЕНИЯ перед удалением
    car = await CarRepository.get_by_id(session, car_id)
    if not car or car.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Access denied or Car not found")

    # ФИКС ОШИБКИ: Передача user_id в CarRepository.delete (для соответствия сигнатуре)
    success = await CarRepository.delete(session, car_id, user_id=user.id)
    if not success:
        # Это должно сработать только если машина была найдена ранее,
        # но по какой-то причине не была удалена (маловероятно)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Car with id {car_id} not found"
        )