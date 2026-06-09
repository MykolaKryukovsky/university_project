from typing import List
from django.shortcuts import get_object_or_404
from django.db.models import Avg
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from ninja import Router
from ninja.errors import HttpError

from .models import Course, StudentProfile, Enrollment
from .auth import JWTAuth, create_access_token
from .schemas import (
    LoginIn, TokenOut, StudentIn, StudentOut,
    CourseIn, CourseOut, GradeIn, MessageResponse
)


auth_router = Router(tags=["Аутентифікація"])
students_router = Router(tags=["Управління Студентами"])
courses_router = Router(tags=["Управління Курсами"])


@auth_router.post("/login", response=TokenOut)
def login(request, data: LoginIn):
    """
    Аутентифікація користувача та видача JWT-токена.

    Приймає логін (username) і пароль. Повертає зашифрований access_token
    для подальшого доступу до захищених операцій API.
    """
    user = authenticate(username=data.username, password=data.password)
    if not user:
        raise HttpError(401, "Неправильний логін або пароль")
    return {"access_token": create_access_token(user)}


@students_router.post("/", response=StudentOut, auth=JWTAuth())
def create_student(request, data: StudentIn):
    """
    Реєстрація нового студента в системі (CRUD: Створення).

    Створює обліковий запис користувача (User) та пов'язаний з ним профіль студента.
    Доступно виключно для викладачів та адміністраторів (is_staff=True).
    """
    if not request.auth.is_staff:
        raise HttpError(403, "Доступ дозволено лише для викладачів")
    if User.objects.filter(username=data.username).exists():
        raise HttpError(400, "Користувач з таким логіном вже існує")

    user = User.objects.create_user(
        username=data.username, password=data.password,
        email=data.email, first_name=data.first_name, last_name=data.last_name
    )
    profile = StudentProfile.objects.create(user=user, student_id=data.student_id)
    return {
        "id": profile.id, "username": user.username,
        "first_name": user.first_name, "last_name": user.last_name, "student_id": profile.student_id
    }


@students_router.get("/", response=List[StudentOut], auth=JWTAuth())
def list_students(request):
    """
    Отримання списку всіх студентів з розрахунком середнього балу (GPA).

    Завантажує профілі студентів і динамічно обчислює середнє арифметичне
    всіх отриманих оцінок за допомогою агрегації PostgreSQL.
    """
    profiles = StudentProfile.objects.all().select_related('user')
    result = []
    for p in profiles:
        avg_grade = p.enrollments.filter(grade__isnull=False).aggregate(Avg('grade'))['grade__avg']
        result.append({
            "id": p.id, "username": p.user.username,
            "first_name": p.user.first_name, "last_name": p.user.last_name,
            "student_id": p.student_id, "average_grade": round(avg_grade, 2) if avg_grade else None
        })
    return result


@courses_router.post("/", response=CourseOut, auth=JWTAuth())
def create_course(request, data: CourseIn):
    """
    Створення нового навчального курсу (CRUD: Створення).

    Додає нову дисципліну до каталогу університету із зазначенням коду та опису.
    Операція дозволена лише для викладачів (Staff).
    """
    if not request.auth.is_staff:
        raise HttpError(403, "Недостатньо прав для створення курсу")
    return Course.objects.create(**data.dict())


@courses_router.get("/", response=List[CourseOut])
def list_courses(request):
    """
    Перегляд каталогу навчальних курсів.

    Повертає повний список доступних дисциплін. Доступ відкритий
    для всіх користувачів без обов'язкової авторизації.
    """
    return Course.objects.all()


@courses_router.post("/{course_id}/enroll", response=MessageResponse, auth=JWTAuth())
def enroll_student(request, course_id: int, student_profile_id: int):
    """
    Реєстрація студента на обраний навчальний курс.

    Створює запис у проміжній таблиці Enrollment. Студент фіксується як слухач курсу.
    Доступно лише для адміністрації.
    """
    if not request.auth.is_staff:
        raise HttpError(403, "Записувати студентів на курси може лише адміністрація")
    student = get_object_or_404(StudentProfile, id=student_profile_id)
    course = get_object_or_404(Course, id=course_id)
    Enrollment.objects.get_or_create(student=student, course=course)
    return {"success": True, "message": "Студента успішно зареєстровано на курс"}


@courses_router.post("/{course_id}/grade/{student_profile_id}", response=MessageResponse, auth=JWTAuth())
def grade_student(request, course_id: int, student_profile_id: int, data: GradeIn):
    """
    Оцінювання студента за результатами навчання на курсі.

    Встановлює або оновлює підсумковий бал (від 0 до 100) для конкретного студента
    на обраному курсі. Операцію оцінювання можуть проводити лише викладачі.
    """
    if not request.auth.is_staff:
        raise HttpError(403, "Виставляти або змінювати оцінки можуть лише викладачі")
    enrollment = get_object_or_404(Enrollment, course_id=course_id, student_id=student_profile_id)
    enrollment.grade = data.grade
    enrollment.save()
    return {"success": True, "message": "Підсумкову оцінку успішно зафіксовано в системі"}
