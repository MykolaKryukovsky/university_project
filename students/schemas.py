from ninja import Schema
from typing import Optional


class LoginIn(Schema):
    """
    Схема для вхідних даних при автентифікації користувача.
    """
    username: str = Schema(description="Логін користувача (username)")
    password: str = Schema(description="Пароль користувача")


class TokenOut(Schema):
    """
    Схема для вихідних даних після успішного входу.
    """
    access_token: str = Schema(description="Зашифрований JWT-токен доступу")
    token_type: str = Schema(default="bearer", description="Тип токена (за замовчуванням bearer)")


class StudentIn(Schema):
    """
    Схема для створення нового облікового запису студента (CRUD: Створення).
    """
    username: str = Schema(description="Унікальний логін для системи")
    password: str = Schema(description="Пароль для доступу до кабінету")
    email: str = Schema(description="Електронна пошта студента")
    first_name: str = Schema(description="Ім'я студента")
    last_name: str = Schema(description="Прізвище студента")
    student_id: str = Schema(description="Номер студенського квитка")


class StudentOut(Schema):
    """
    Схема для відображення профілю студента у відповідях API.
    """
    id: int = Schema(description="Унікальний ID профілю в базі даних")
    username: str = Schema(description="Логін студента")
    first_name: str = Schema(description="Ім'я")
    last_name: str = Schema(description="Прізвище")
    student_id: str = Schema(description="Номер студенського квитка")
    average_grade: Optional[float] = Schema(default=None, description="Динамічно обчислений середній бал (GPA)")


class CourseIn(Schema):
    """
    Схема для створення або оновлення навчального курсу (CRUD).
    """
    title: str = Schema(description="Повна назва навчальної дисципліни")
    code: str = Schema(description="Унікальний академічний код курсу (наприклад, MATH-101)")
    description: Optional[str] = Schema(default=None, description="Детальний опис програми курсу")


class CourseOut(Schema):
    """
    Схема для відображення інформації про курс у відповідях API.
    """
    id: int = Schema(description="Унікальний ID курсу в базі данных")
    title: str = Schema(description="Назва курсу")
    code: str = Schema(description="Академічний код курсу")
    description: str = Schema(description="Опис або навчальна программа")


class GradeIn(Schema):
    """
    Схема для виставлення або оновлення оцінки студенту за курс.
    """
    grade: int = Schema(description="Підсумкова оцінка за 100-бальною шкалою (від 0 до 100)")


class MessageResponse(Schema):
    """
    Універсальна схема для повернення текстових статусів та повідомлень від API.
    """
    success: bool = Schema(description="Статус виконання операції (True/False)")
    message: str = Schema(description="Текстове пояснення результату операції українською мовою")
