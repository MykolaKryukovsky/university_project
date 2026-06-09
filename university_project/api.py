from ninja import NinjaAPI
from students.router import auth_router, students_router, courses_router


api = NinjaAPI(
    title="Система Управления Студентами API",
    version="1.0.0",
    description="Независимый микросервис курсов и успеваемости студентов"
)

api.add_router("/auth", auth_router)
api.add_router("/students", students_router)
api.add_router("/courses", courses_router)
