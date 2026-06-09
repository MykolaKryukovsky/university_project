from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Course(models.Model):
    """
    Модель для представлення навчального курсу (дисципліни).

    Зберігає інформацію про назву курсу, його унікальний академічний код
    та детальний опис навчальної програми.
    """
    title = models.CharField(max_length=255, verbose_name="Назва курсу")
    code = models.CharField(max_length=20, unique=True, verbose_name="Код курсу")
    description = models.TextField(blank=True, verbose_name="Опис курсу")

    class Meta:
        verbose_name = "Курс"
        verbose_name_plural = "Курси"

    def __str__(self):
        return f"{self.code} — {self.title}"


class StudentProfile(models.Model):
    """
    Модель профілю студента.

    Розширює стандартну модель користувача Django (User) за допомогою
    зв'язку OneToOne. Містить унікальний номер студентського квитка
    та пов'язані навчальні курси через проміжну таблицю оцінок.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
        verbose_name="Користувач"
    )
    student_id = models.CharField(max_length=20, unique=True, verbose_name="Номер студентського")
    courses = models.ManyToManyField(
        Course,
        through='Enrollment',
        related_name="students",
        verbose_name="Навчальні курси"
    )

    class Meta:
        verbose_name = "Профіль студента"
        verbose_name_plural = "Профілі студентів"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.student_id})"


class Enrollment(models.Model):
    """
    Проміжна модель для реєстрації студентів на курси та фіксації оцінок.

    Реалізує зв'язок 'багато-до-багатьох'. Зберігає дату запису на дисципліну
    та підсумкову оцінку за 100-бальною шкалою, яка виставляється викладачем.
    """
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="Студент"
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="Курс"
    )
    enrolled_at = models.DateField(auto_now_add=True, verbose_name="Дата реєстрації")
    grade = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Підсумкова оцінка"
    )

    class Meta:
        # Студент не може бути зареєстрований на один і той самий курс двічі
        unique_together = ('student', 'course')
        verbose_name = "Реєстрація на курс"
        verbose_name_plural = "Реєстрації на курси"

    def __str__(self):
        return f"{self.student.student_id} <-> {self.course.code} ({self.grade or 'Немає оцінки'})"
