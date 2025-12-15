from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import CarOrm
from schemas.car import CarCreate


class CarRepository:
    @staticmethod
    async def get_all(session: AsyncSession, user_id: int):
        query = select(CarOrm).where(CarOrm.user_id == user_id)
        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_id(session: AsyncSession, car_id: int):
        query = select(CarOrm).where(CarOrm.id == car_id)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create(session: AsyncSession, car_data: CarCreate, user_id: int):
        car_dict = car_data.model_dump()
        car_dict["user_id"] = user_id

        new_car = CarOrm(**car_dict)
        session.add(new_car)
        await session.commit()
        await session.refresh(new_car)
        return new_car

    @staticmethod
    async def update(session: AsyncSession, car_id: int, car_data: dict, user_id: int):
        query = select(CarOrm).where(CarOrm.id == car_id, CarOrm.user_id == user_id)
        result = await session.execute(query)
        car = result.scalar_one_or_none()

        if car:
            for key, value in car_data.items():
                setattr(car, key, value)
            await session.commit()
            await session.refresh(car)
        return car

    @staticmethod
    async def delete(session: AsyncSession, car_id: int, user_id: int):
        query = select(CarOrm).where(CarOrm.id == car_id, CarOrm.user_id == user_id)
        result = await session.execute(query)
        car = result.scalar_one_or_none()

        if car:
            await session.delete(car)
            await session.commit()
            return True
        return False