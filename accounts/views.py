from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from stories.models import Story
from .forms import ProfileForm, SignupForm


def signup(request):
    if request.user.is_authenticated:
        return redirect("stories:home")
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Bindery, {user.username}.")
            return redirect("stories:home")
    else:
        form = SignupForm()
    return render(request, "accounts/signup.html", {"form": form})


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    stories = Story.objects.filter(author=profile_user, is_published=True).order_by("-updated_at")
    is_following = (
        request.user.is_authenticated
        and request.user.following.filter(following=profile_user).exists()
    )
    return render(
        request,
        "accounts/profile.html",
        {
            "profile_user": profile_user,
            "stories": stories,
            "is_following": is_following,
        },
    )


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:profile", username=request.user.username)
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, "accounts/edit_profile.html", {"form": form})
