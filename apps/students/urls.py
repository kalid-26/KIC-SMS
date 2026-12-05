from django.urls import path
from . import views

app_name = "students"

urlpatterns = [
    # student urls
    path("register/", views.register_student, name="register_student"),

    path("list/", views.student_list, name="student_list"),

    path("<int:pk>/", views.student_detail, name="student_detail"),
    path("<int:pk>/edit/", views.student_edit, name="student_edit"),
    path("<int:pk>/archive/", views.archive_student, name="archive_student"),
    path("<int:pk>/reactivate/", views.reactivate_student, name="reactivate_student",),
]