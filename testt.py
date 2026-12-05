from apps.students.forms import StudentRegistrationForm

form = StudentRegistrationForm(data={
    "first_name": "Mohammed",
    "last_name": "Ahmed",
    "gender": "MALE",
    "city": "Addis Ababa",
    "date_of_birth": "2030-01-01",
    "estimated_age": "",
    "guardian_first_name": "Abdullah",
    "guardian_last_name": "Ahmed",
    "guardian_gender": "MALE",
    "relationship": "FATHER",
    "primary_phone": "0912345678",
    "quran_level": "1",
    "classroom": "1",
    "academic_level": "ELEMENTARY",
    "program": "MORNING",
})

print(form.is_valid())
print(form.errors)