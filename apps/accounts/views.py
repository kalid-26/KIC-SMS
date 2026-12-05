from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib import messages

   

# Create your views here.

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:admin_dashboard")
    
    if request.method == "POST":
        email = request.POST.get("email","").strip()
        password = request.POST.get("password")
        remember = request.POST.get("remember") == "on"

        user = authenticate(
            request,
            email=email,
            password=password
        )

        if user is None:
            messages.error(request, "Invalid email or password")
            return render(request, "authentication/login.html")
        login(request, user)

        if remember:
            request.session.set_expiry(60 * 60 * 24 * 14)
        else:
            request.session.set_expiry(0)

        next_url = request.POST.get("next") or request.GET.get("next")

        if next_url and url_has_allowed_host_and_scheme(
            next_url, 
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)

        return redirect("dashboard:admin_dashboard")
    return render(request, "authentication/login.html")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("accounts:login")