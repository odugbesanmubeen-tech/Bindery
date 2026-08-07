from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from stories.models import Chapter, Story

from .forms import CommentForm
from .models import Follow, Library, Like


def _redirect_back(request, fallback="stories:home"):
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER")
    return redirect(next_url or fallback)


@login_required
@require_POST
def toggle_like(request, chapter_id):
    chapter = get_object_or_404(Chapter, pk=chapter_id)
    like, created = Like.objects.get_or_create(user=request.user, chapter=chapter)
    if not created:
        like.delete()
    return _redirect_back(request)


@login_required
@require_POST
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    if target != request.user:
        follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
        if not created:
            follow.delete()
    return _redirect_back(request)


@login_required
@require_POST
def toggle_library(request, slug):
    story = get_object_or_404(Story, slug=slug)
    entry, created = Library.objects.get_or_create(user=request.user, story=story)
    if not created:
        entry.delete()
    return _redirect_back(request)


@login_required
@require_POST
def add_comment(request, chapter_id):
    chapter = get_object_or_404(Chapter, pk=chapter_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.chapter = chapter
        comment.user = request.user
        comment.save()
    else:
        messages.error(request, "Comment couldn't be posted — try again.")
    return _redirect_back(request)


@login_required
def my_library(request):
    entries = Library.objects.filter(user=request.user).select_related("story", "story__author")
    return render(request, "stories/library.html", {"entries": entries})
