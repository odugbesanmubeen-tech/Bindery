from django.contrib import admin

from .models import Chapter, Genre, Story


class ChapterInline(admin.TabularInline):
    model = Chapter
    extra = 0
    fields = ("order", "title", "is_published", "read_count")
    readonly_fields = ("read_count",)


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "is_published", "updated_at")
    list_filter = ("status", "is_published", "genres")
    search_fields = ("title", "author__username")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ChapterInline]


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
