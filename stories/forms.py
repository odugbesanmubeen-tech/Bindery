from django import forms

from .models import Chapter, Genre, Story


class StoryForm(forms.ModelForm):
    genres = forms.ModelMultipleChoiceField(
        queryset=Genre.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = Story
        fields = ["title", "description", "cover", "genres", "status", "is_published"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }


class ChapterForm(forms.ModelForm):
    class Meta:
        model = Chapter
        fields = ["title", "content", "order", "is_published"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 18}),
        }
