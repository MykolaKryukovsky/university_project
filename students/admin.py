from django.contrib import admin
from django.db.models import Avg
from .models import Course, StudentProfile, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """
    Конфігурація панелі адміністратора для управління курсами.

    Відображає код, назву дисципліни та динамічно рахує кількість
    зареєстрованих студентів на кожному курсі.
    """
    list_display = ('code', 'title', 'get_students_count')
    search_fields = ('code', 'title')

    @admin.display(description="Студентів на курсі")
    def get_students_count(self, obj):
        """Повертає загальну кількість студентів, записаних на цей курс."""
        return obj.enrollments.count()


class EnrollmentInline(admin.TabularInline):
    """
    Вбудована (Inline) панель для управління оцінками.

    Дозволяє адміністратору або викладачу переглядати, додавати курси
    та виставляти оцінки студенту прямо всередині сторінки його профілю.
    """
    model = Enrollment
    extra = 1


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    """
    Конфігурація панелі адміністратора для управління профілями студентів.

    Показує інформацію про номери студентських квитків, ФІО, Email
    та автоматично обчислює середній підсумковий бал (GPA) для кожного студента.
    """
    list_display = ('student_id', 'get_full_name', 'get_email', 'get_average_grade')
    search_fields = ('student_id', 'user__username', 'user__first_name', 'user__last_name')
    inlines = [EnrollmentInline]

    @admin.display(description="ПІБ Студента")
    def get_full_name(self, obj):
        """Повертає повне ім'я студента, або його логін, якщо ім'я не вказано."""
        return obj.user.get_full_name() or obj.user.username

    @admin.display(description="Email")
    def get_email(self, obj):
        """Відображає контактну електронну пошту студента."""
        return obj.user.email

    @admin.display(description="Середній бал (GPA)")
    def get_average_grade(self, obj):
        """Динамічно обчислює середнє арифметичне всіх оцінок студента за 100-бальною шкалою."""
        avg = obj.enrollments.filter(grade__isnull=False).aggregate(Avg('grade'))['grade__avg']
        return round(avg, 1) if avg else "Немає оцінок"


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    """
    Конфігурація панелі адміністратора для ведення відомостей успішності.

    Дозволяє фільтрувати записи за дисциплінами та датами, шукати студентів
    і редагувати підсумкові оцінки в один клік прямо із загального списку.
    """
    list_display = ('student', 'course', 'grade', 'enrolled_at')
    list_filter = ('course', 'enrolled_at')
    search_fields = ('student__student_id', 'course__code')
    list_editable = ('grade',)
