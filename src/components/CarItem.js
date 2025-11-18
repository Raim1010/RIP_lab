import React, { useState } from 'react';
import CarForm from './CarForm';

function CarItem({ car, onDelete, onUpdate }) {
  const [isEditing, setIsEditing] = useState(false);

  const handleUpdate = (updatedData) => {
    onUpdate(updatedData);
    setIsEditing(false);
  };

  return (
    <div className="car-item">
      {isEditing ? (
        <CarForm
          editableCar={car}
          onSubmit={handleUpdate}
          onCancel={() => setIsEditing(false)}
        />
      ) : (
        
        <>
          <div className="car-info">
            <strong>{car.brand} {car.model}</strong> ({car.year}) - ${car.price}
          </div>
          <div className="car-actions">
            <button onClick={() => setIsEditing(true)}>Редактировать</button>
            <button onClick={() => onDelete(car.id)}>Удалить</button>
          </div>
        </>
      )}
    </div>
  );
}

export default CarItem;