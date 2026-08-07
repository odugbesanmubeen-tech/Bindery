from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from interactions.forms import CommentForm
from interactions.models import Like, Library

from .forms import ChapterForm, StoryForm
from .models import Chapter, Genre, Story


def home(request):
    stories = Story.objects.filter(is_published=True).select_related("author")
    genre_slug = request.GET.get("genre")
    if genre_slug:
        stories = stories.filter(genres__slug=genre_slug)

    paginator = Paginator(stories, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "stories/home.html",
        {
            "page_obj": page_obj,
            "genres": Genre.objects.all(),
            "active_genre": genre_slug,
        },
    )


def search(request):
    query = request.GET.get("q", "").strip()
    results = Story.objects.none()
    if query:
        results = Story.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(author__username__icontains=query),
            is_published=True,
        ).distinct()
    return render(request, "stories/search.html", {"query": query, "results": results})


def story_detail(request, slug):
    story = get_object_or_404(Story, slug=slug)
    chapters = story.chapters.filter(is_published=True).order_by("order")
    in_library = (
        request.user.is_authenticated
        and Library.objects.filter(user=request.user, story=story).exists()
    )
    return render(
        request,
        "stories/story_detail.html",
        {"story": story, "chapters": chapters, "in_library": in_library},
    )


def chapter_read(request, slug, order):
    story = get_object_or_404(Story, slug=slug)
    chapter = get_object_or_404(Chapter, story=story, order=order, is_published=True)

    Chapter.objects.filter(pk=chapter.pk).update(read_count=chapter.read_count + 1)

    comments = chapter.comments.select_related("user").order_by("-created_at")
    comment_form = CommentForm()
    liked = (
        request.user.is_authenticated
        and Like.objects.filter(user=request.user, chapter=chapter).exists()
    )

    return render(
        request,
        "stories/chapter_read.html",
        {
            "story": story,
            "chapter": chapter,
            "comments": comments,
            "comment_form": comment_form,
            "liked": liked,
            "next_chapter": chapter.next_chapter(),
            "previous_chapter": chapter.previous_chapter(),
        },
    )


@login_required
def story_create(request):
    if request.method == "POST":
        form = StoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.author = request.user
            story.save()
            form.save_m2m()
            messages.success(request, "Your story has been created. Add a first chapter to publish it.")
            return redirect("stories:detail", slug=story.slug)
    else:
        form = StoryForm()
    return render(request, "stories/story_form.html", {"form": form, "mode": "create"})


@login_required
def story_edit(request, slug):
    story = get_object_or_404(Story, slug=slug, author=request.user)
    if request.method == "POST":
        form = StoryForm(request.POST, request.FILES, instance=story)
        if form.is_valid():
            form.save()
            messages.success(request, "Story updated.")
            return redirect("stories:detail", slug=story.slug)
    else:
        form = StoryForm(instance=story)
    return render(request, "stories/story_form.html", {"form": form, "mode": "edit", "story": story})


@login_required
def chapter_create(request, slug):
    story = get_object_or_404(Story, slug=slug, author=request.user)
    next_order = (story.chapters.count() or 0) + 1
    if request.method == "POST":
        form = ChapterForm(request.POST)
        if form.is_valid():
            chapter = form.save(commit=False)
            chapter.story = story
            chapter.save()
            messages.success(request, f"Chapter {chapter.order} published.")
            return redirect("stories:chapter", slug=story.slug, order=chapter.order)
    else:
        form = ChapterForm(initial={"order": next_order})
    return render(request, "stories/chapter_form.html", {"form": form, "story": story, "mode": "create"})


@login_required
def chapter_edit(request, slug, order):
    story = get_object_or_404(Story, slug=slug, author=request.user)
    chapter = get_object_or_404(Chapter, story=story, order=order)
    if request.method == "POST":
        form = ChapterForm(request.POST, instance=chapter)
        if form.is_valid():
            form.save()
            messages.success(request, "Chapter updated.")
            return redirect("stories:chapter", slug=story.slug, order=chapter.order)
    else:
        form = ChapterForm(instance=chapter)
    return render(request, "stories/chapter_form.html", {"form": form, "story": story, "mode": "edit", "chapter": chapter})
