from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Genre(models.Model):
    name = models.CharField(max_length=40, unique=True)
    slug = models.SlugField(max_length=40, unique=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Story(models.Model):
    STATUS_ONGOING = "ongoing"
    STATUS_COMPLETED = "completed"
    STATUS_HIATUS = "hiatus"
    STATUS_CHOICES = [
        (STATUS_ONGOING, "Ongoing"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_HIATUS, "On hiatus"),
    ]

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="stories")
    description = models.TextField(max_length=1000)
    cover = models.ImageField(upload_to="covers/", blank=True, null=True)
    genres = models.ManyToManyField(Genre, blank=True, related_name="stories")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_ONGOING)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name_plural = "stories"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Story.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                counter += 1
                slug = f"{base_slug}-{counter}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("stories:detail", kwargs={"slug": self.slug})

    @property
    def chapter_count(self):
        return self.chapters.filter(is_published=True).count()

    @property
    def total_reads(self):
        return self.chapters.aggregate(total=models.Sum("read_count"))["total"] or 0

    @property
    def library_count(self):
        return self.libraries.count()


class Chapter(models.Model):
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="chapters")
    title = models.CharField(max_length=150)
    content = models.TextField()
    order = models.PositiveIntegerField(help_text="Chapter number within the story")
    is_published = models.BooleanField(default=True)
    read_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order"]
        unique_together = ("story", "order")

    def __str__(self):
        return f"{self.story.title} — Ch. {self.order}: {self.title}"

    def get_absolute_url(self):
        return reverse("stories:chapter", kwargs={"slug": self.story.slug, "order": self.order})

    @property
    def word_count(self):
        return len(self.content.split())

    def next_chapter(self):
        return Chapter.objects.filter(story=self.story, order__gt=self.order, is_published=True).order_by("order").first()

    def previous_chapter(self):
        return Chapter.objects.filter(story=self.story, order__lt=self.order, is_published=True).order_by("-order").first()
