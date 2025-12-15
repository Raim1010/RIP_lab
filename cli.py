import asyncio
import sys
from database.engine import async_session
from logic.repository import CarRepository
from schemas.car import CarCreate, CarUpdate
from pydantic import ValidationError


def prompt(text, default=None):
    if default:
        user_input = input(f"{text} [{default}]: ")
        return user_input if user_input else default
    else:
        return input(f"{text}: ")


async def list_cars(session):
    cars = await CarRepository.get_all(session)

    print("\nСписок автомобилей")
    if not cars:
        print("Каталог пуст")
        return

    print(f"{'ID':<5} {'Марка':<15} {'Модель':<15} {'Год':<6} {'Цена'}")
    print("-" * 50)
    for car in cars:
        print(f"{car.id:<5} {car.brand:<15} {car.model:<15} {car.year:<6} {car.price}")
    print("-" * 50 + "\n")


async def create_car(session):
    print("\nДобавление автомобиля")

    data = {
        "brand": prompt("Введите марку"),
        "model": prompt("Введите модель"),
        "year": prompt("Введите год"),
        "price": prompt("Введите цену"),
    }

    try:
        car_data = CarCreate(**data)

        await CarRepository.create(session, car_data)
        print("Автомобиль успешно добавлен\n")

    except ValidationError as e:
        print("Ошибка валидации данных:")
        for error in e.errors():
            print(f"   Поле '{error['loc'][0]}': {error['msg']}")
        print()
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")


async def update_car(session):
    print("\nРедактирование")
    car_id_input = prompt("Введите ID авто для изменения")

    if not car_id_input.isdigit():
        print("ID должен быть числом")
        return

    car_id = int(car_id_input)

    car = await CarRepository.get_by_id(session, car_id)

    if not car:
        print("Автомобиль с таким ID не найден.")
        return

    print("Оставьте поле пустым, чтобы сохранить текущее значение.")

    update_data_raw = {
        "brand": prompt("Марка", default=car.brand),
        "model": prompt("Модель", default=car.model),
        "year": prompt("Год", default=str(car.year)),
        "price": prompt("Цена", default=str(car.price)),
    }


    try:
        update_schema = CarUpdate(**update_data_raw)
        update_data = update_schema.model_dump(exclude_none=True)

        if not update_data:
            print("Не было введено ни одного поля для обновления")
            return

        await CarRepository.update(session, car_id, update_data)
        print("Автомобиль обновлен\n")

    except ValidationError as e:
        print("Ошибка валидации данных:")
        for error in e.errors():
            field_name = error['loc'][0] if error['loc'] else "Общие данные"
            print(f"   Поле '{field_name}': {error['msg']}")
        print()
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")


async def delete_car(session):
    print("\nУдаление")
    car_id_input = prompt("Введите ID авто для удаления")

    if not car_id_input.isdigit():
        print("ID должен быть числом")
        return

    car_id = int(car_id_input)

    success = await CarRepository.delete(session, car_id)

    if success:
        print("Автомобиль удален\n")
    else:
        print("Автомобиль с таким ID не найден\n")


async def main():
    async with async_session() as session:
        while True:
            print("Выберите действие:")
            print("1. Список авто")
            print("2. Добавить авто")
            print("3. Редактировать авто")
            print("4. Удалить авто")
            print("5. Выход")

            choice = input("Ваш выбор: ")

            if choice == '1':
                await list_cars(session)
            elif choice == '2':
                await create_car(session)
            elif choice == '3':
                await update_car(session)
            elif choice == '4':
                await delete_car(session)
            elif choice == '5':
                print("Выход...")
                sys.exit()
            else:
                print("Неверный ввод, попробуйте еще раз.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nПрограмма завершена.")