from django.urls import path

from . import views

app_name = "stories"

urlpatterns = [
    path("", views.home, name="home"),
    path("search/", views.search, name="search"),
    path("story/new/", views.story_create, name="story_create"),
    path("story/<slug:slug>/", views.story_detail, name="detail"),
    path("story/<slug:slug>/edit/", views.story_edit, name="story_edit"),
    path("story/<slug:slug>/chapter/new/", views.chapter_create, name="chapter_create"),
    path("story/<slug:slug>/chapter/<int:order>/", views.chapter_read, name="chapter"),
    path("story/<slug:slug>/chapter/<int:order>/edit/", views.chapter_edit, name="chapter_edit"),
]
