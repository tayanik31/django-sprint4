from django import forms
from .models import Post

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # Поля, которые пользователь заполняет сам. 
        # author, is_published и pub_date мы будем задавать в коде.
        fields = ('title', 'text', 'image', 'category', 'location', 'pub_date')
        
        widgets = {
            'text': forms.Textarea(attrs={'rows': 5}),
            # Если нужен календарик для даты, можно добавить виджет, 
            # но здесь даты в форме нет, она будет ставиться автоматически.
        }
from .models import Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
        }