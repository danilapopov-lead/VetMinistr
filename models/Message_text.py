from pydantic import BaseModel, Field
from typing import Optional, List


class BaseTool:

    class EmptyArgs:
        pass

    class Color(BaseModel):
        color:str = Field(description="цвет который нужно показать, могут быть следующие варианты:айвори,розовый,атлас")


    class Url(BaseModel):
        url:str = Field(description="ссылка на пост инстаграмма")


    class Kontract(BaseModel):
        language:str = Field(description="Язык на котором должен быть контракт: ru,en")
        age:str = Field(description="Возраст на который нужно пошить: women, child")


    class Photo(BaseModel):
        name:str = Field(description="Название товара ")
        img_articul:str = Field(description="Артикул товара который ты узнаешь с помощью searchProduct, Не выдумывай!")



    class Base(BaseModel):

        name: Optional[str] = Field(None, description="Название платья. Всегда переводи на русский язык. Например вместо Chloe пиши Хлоя")
        article: Optional[str] = Field(None, description="Артикул платья")
        price: Optional[str] = Field(None, description="Цена платья должна быть в виде $n где n число. Например $500. Обязательно используй $")
        measurements: Optional[str] = Field(None, description="Размеры платья")
        description: Optional[str] = Field(None, description="Описание платья")
        materials: Optional[List[str]] = Field(None, description="Материалы, использованные в платье")
        production_time: Optional[List[str]] = Field(None, description="Время производства платья")
        prices: Optional[dict] = Field(None, description="Цены в зависимости от возраста")

        

    class Data(BaseModel):
        customer_name: Optional[str] = Field(None,description="Имя покупателя")
        phone_number: Optional[str] = Field(None, description="Номер телефона родителя (10-12 цифр).")
        child_age: Optional[int] = Field(None, description="Возраст ребенка.")
        budget: Optional[float] = Field(None, description="Бюджет на заказ.")
        chest: Optional[float] = Field(None, description="Мерки груди (в см).")
        waist: Optional[float] = Field(None, description="Мерки талии (в см).")
        dress_length: Optional[str] = Field(None, description="Длина платья из фасона.")
        style: Optional[str] = Field(None, description="Фасон платья или название.")
        country: Optional[str] = Field(None, description="Страна и город клиента.")
        contract_agreement: Optional[bool] = Field(None, description="Ознакомлен ли клиент с контрактом.")
        order_cost: Optional[float] = Field(None, description="Стоимость заказа.")
        photos: Optional[list["BaseTool.Photo"]] = Field(None, description="Список фотографий товара.")
