from django.urls import path

from . import views

app_name = "interactions"

urlpatterns = [
    path("chapter/<int:chapter_id>/like/", views.toggle_like, name="toggle_like"),
    path("chapter/<int:chapter_id>/comment/", views.add_comment, name="add_comment"),
    path("user/<str:username>/follow/", views.toggle_follow, name="toggle_follow"),
    path("story/<slug:slug>/library/", views.toggle_library, name="toggle_library"),
    path("library/", views.my_library, name="my_library"),
]
