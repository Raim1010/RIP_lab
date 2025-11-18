import React, { useState, useEffect } from 'react';
import CarItem from './CarItem';
import CarForm from './CarForm';

function CarList() {
  const [cars, setCars] = useState([]);
  
  const API_URL = 'http://127.0.0.1:8000/cars';

  useEffect(() => {
    fetch(API_URL)
      .then(response => response.json())
      .then(data => setCars(data))
      .catch(error => console.error('Ошибка загрузки:', error));
  }, []);

  const handleAddCar = (newCarData) => {
    const formData = new FormData();
    formData.append('brand', newCarData.brand);
    formData.append('model', newCarData.model);
    formData.append('year', newCarData.year);
    formData.append('price', newCarData.price);

    fetch(API_URL, {
      method: 'POST',
      body: formData,
    })
      .then(response => {
        if (!response.ok) throw new Error('Ошибка при создании');
        return response.json();
      })
      .then(savedCar => {
        setCars(prevCars => [...prevCars, savedCar]);
      })
      .catch(error => console.error('Ошибка:', error));
  };

  const handleDeleteCar = (carId) => {
    fetch(`${API_URL}/${carId}`, {
      method: 'DELETE',
    })
      .then(response => {
        if (response.ok) {
          setCars(prevCars => prevCars.filter(car => car.id !== carId));
        } else {
          console.error('Не удалось удалить объект');
        }
      })
      .catch(error => console.error('Ошибка:', error));
  };

  const handleUpdateCar = (updatedCarData) => {
    fetch(`${API_URL}/${updatedCarData.id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        brand: updatedCarData.brand,
        model: updatedCarData.model,
        year: updatedCarData.year,
        price: updatedCarData.price
      }),
    })
      .then(response => {
          if (!response.ok) throw new Error('Ошибка при обновлении');
          return response.json();
      })
      .then(savedCar => {
        setCars(prevCars =>
          prevCars.map(car =>
            car.id === savedCar.id ? savedCar : car
          )
        );
      })
      .catch(error => console.error('Ошибка:', error));
  };

  return (
    <div className="car-list-container">
      <h2>Автосалон</h2>
      <CarForm onSubmit={handleAddCar} />
      <h3>Список автомобилей</h3>
      <div className="car-list">
        {cars.map(car => (
          <CarItem
            key={car.id}
            car={car}
            onDelete={handleDeleteCar}
            onUpdate={handleUpdateCar}
          />
        ))}
      </div>
    </div>
  );
}

export default CarList;