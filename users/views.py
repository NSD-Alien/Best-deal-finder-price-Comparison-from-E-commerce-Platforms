from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from .forms import CustomUserCreationForm, UpdateProfileForm

def registration(request):
    if request.user.is_authenticated:
        return redirect('users:profile')
        
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in after registration
            login(request, user)
            messages.success(request, "Account created successfully! Welcome to DekhoDeals!")
            return redirect('users:profile')
    else:
        form = CustomUserCreationForm()
    return render(request, "users/registration.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('users:profile')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.full_name}!")
            next_url = request.GET.get('next', 'users:profile')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, "users/login.html")

@login_required
def profile_view(request):
    return render(request, "users/profile.html")

@login_required
def update_profile(request):
    if request.method == "POST":
        form = UpdateProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect("users:profile")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UpdateProfileForm(instance=request.user)

    return render(request, "users/update_profile.html", {"form": form})

@login_required
def settings_view(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "change_email":
            new_email = request.POST.get("new_email")
            if new_email and new_email != request.user.email:
                request.user.email = new_email
                request.user.save()
                messages.success(request, "Your email has been updated successfully!")
            else:
                messages.error(request, "Please enter a different email address.")

        elif action == "change_password":
            form = PasswordChangeForm(request.user, request.POST)
            if form.is_valid():
                user = form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Your password has been changed successfully!")
            else:
                messages.error(request, "Please correct the password errors.")

    password_form = PasswordChangeForm(request.user)
    return render(request, "users/settings.html", {"password_form": password_form})
