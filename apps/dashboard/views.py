from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from apps.students.forms import StudentRegistrationForm

# Create your views here.
@login_required
def dashboard_view(request):
    return render(request, "dashboard/admin_dashboard.html")