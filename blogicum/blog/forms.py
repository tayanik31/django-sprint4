from datetime import timedelta
from django import forms
from django.utils import timezone
from .models import Post, Comment


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('title', 'text', 'image', 'category', 'location', 'pub_date', 'is_published')
        widgets = {
            'text': forms.Textarea(attrs={'rows': 5}),
            'pub_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            local_now = timezone.localtime(timezone.now())
            self.initial['pub_date'] = local_now.strftime('%Y-%m-%dT%H:%M')
        self.fields['pub_date'].input_formats = ('%Y-%m-%dT%H:%M',)

    def clean_pub_date(self):
        pub_date = self.cleaned_data.get('pub_date')
        if pub_date and not self.instance.pk:
            local_now = timezone.localtime(timezone.now())
            if pub_date.date() < local_now.date():
                raise forms.ValidationError('Дата публикации не может быть в прошлом!')
        return pub_date


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
        }