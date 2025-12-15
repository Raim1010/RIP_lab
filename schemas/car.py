from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
import datetime

current_year = datetime.date.today().year

class CarBase(BaseModel):
    brand: str = Field(..., min_length=1, max_length=50, description="Марка автомобиля")
    model: str = Field(..., min_length=1, max_length=50, description="Модель автомобиля")
    year: int = Field(..., gt=1900, le=current_year, description="Год выпуска (не может быть в будущем)")
    price: float = Field(..., gt=0, description="Цена (должна быть больше нуля)")


class CarCreate(CarBase):
    pass


class Car(CarBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

class CarUpdate(BaseModel):
    brand: Optional[str] = Field(None, min_length=1, max_length=50, description="Марка автомобиля")
    model: Optional[str] = Field(None, min_length=1, max_length=50, description="Модель автомобиля")
    year: Optional[int] = Field(None, gt=1900, le=current_year, description="Год выпуска (не может быть в будущем)")
    price: Optional[float] = Field(None, gt=0, description="Цена (должна быть больше нуля)")