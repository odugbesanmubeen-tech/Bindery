from django.contrib import admin

from .models import Comment, Follow, Library, Like

admin.site.register(Comment)
admin.site.register(Like)
admin.site.register(Follow)
admin.site.register(Library)
