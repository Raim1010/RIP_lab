import React, { useState, useEffect } from 'react';

function CarForm({ onSubmit, editableCar, onCancel }) {
  const [formData, setFormData] = useState({
    brand: '',
    model: '',
    year: '',
    price: ''
  });

  useEffect(() => {
    if (editableCar) {
      setFormData(editableCar);
    }
  }, [editableCar]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prevData => ({
      ...prevData,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
    if (!editableCar) {
      setFormData({ brand: '', model: '', year: '', price: '' });
    }
  };

  return (
    <form onSubmit={handleSubmit} className="car-form">
      <input
        type="text"
        name="brand"
        value={formData.brand}
        onChange={handleChange}
        placeholder="Марка"
        required
      />
      <input
        type="text"
        name="model"
        value={formData.model}
        onChange={handleChange}
        placeholder="Модель"
        required
      />
      <input
        type="number"
        name="year"
        value={formData.year}
        onChange={handleChange}
        placeholder="Год"
        required
      />
      <input
        type="number"
        name="price"
        value={formData.price}
        onChange={handleChange}
        placeholder="Цена"
        required
      />
      <div className="form-buttons">
        <button type="submit">{editableCar ? 'Сохранить' : 'Добавить'}</button>
        {editableCar && <button type="button" onClick={onCancel}>Отмена</button>}
      </div>
    </form>
  );
}

export default CarForm;