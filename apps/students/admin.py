from django.contrib import admin

from apps.students.models import (
    Classroom, 
    Student, 
    StudentGuardian, 
    Guardian, 
    QuranLevel, 
    RegistrationSequence
)

# Register your models here.
admin.site.register(Classroom)
admin.site.register(Student)
admin.site.register(Guardian)
admin.site.register(QuranLevel)
admin.site.register(RegistrationSequence)
admin.site.register(StudentGuardian)