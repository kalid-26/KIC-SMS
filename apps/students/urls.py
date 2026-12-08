from django.urls import path
from . import views

app_name = "students"

urlpatterns = [
    # Student URLs
    path("register/", views.register_student, name="register_student"),

    path("list/", views.student_list, name="student_list"),

    path("<int:pk>/", views.student_detail, name="student_detail"),
    path("<int:pk>/edit/", views.student_edit, name="student_edit"),
    path("<int:pk>/archive/", views.archive_student, name="archive_student"),
    path("<int:pk>/reactivate/", views.reactivate_student, name="reactivate_student"),


    # Guardian URLs
    path("guardians/register/", views.register_guardian, name="register_guardian"),
    path("guardians/list/", views.guardian_list, name="guardian_list"),
    path("guardians/<int:pk>/", views.guardian_detail, name="guardian_detail"),
    path("guardians/<int:pk>/edit/", views.guardian_edit, name="guardian_edit"),

    # Classroom URLs
    path("classrooms/list/", views.classroom_list, name="classroom_list"),
    path("classrooms/register/", views.classroom_create, name="classroom_create"),
    path("classrooms/<int:pk>/edit/", views.classroom_edit, name="classroom_edit"),
    path("classrooms/<int:pk>/deactivate/", views.classroom_deactivate, name="classroom_deactivate"),
    path("classrooms/<int:pk>/reactivate/", views.classroom_reactivate, name="classroom_reactivate"),

    # Quran Level URLs
    path("quran-levels/", views.quran_level_list, name="quran_level_list"),
    path("quran-levels/register/", views.quran_level_create, name="quran_level_create"),
    path("quran-levels/<int:pk>/edit/", views.quran_level_edit, name="quran_level_edit"),
    path("quran-levels/<int:pk>/deactivate/", views.quran_level_deactivate, name="quran_level_deactivate"),
    path("quran-levels/<int:pk>/activate/", views.quran_level_activate, name="quran_level_activate"),

]