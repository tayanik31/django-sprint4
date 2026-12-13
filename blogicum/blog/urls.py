from django.urls import path
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.edit import UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.forms import UserChangeForm
from .views import (
    index, post_detail, category_posts, 
    ProfileDetailView, ProfileUpdateView, 
    PostCreateView, PostUpdateView, 
    add_comment, CommentUpdateView, PostDeleteView, CommentDeleteView
)




app_name = 'blog'


urlpatterns = [
    # 1. Сначала более специфичные маршруты
    path('posts/create/', PostCreateView.as_view(), name='create_post'),
    path('posts/<int:post_id>/edit/', PostUpdateView.as_view(), name='edit_post'),
    path('posts/<int:post_id>/delete/', PostDeleteView.as_view(), name='delete_post'),
    
    # 2. Потом общие маршруты
    path('posts/<int:post_id>/', post_detail, name='post_detail'),
    path('category/<slug:category_slug>/', category_posts, name='category_posts'),
    path('', index, name='index'),
    path('posts/<int:post_id>/comment/', add_comment, name='add_comment'),
    path('posts/<int:post_id>/edit_comment/<int:comment_id>/', CommentUpdateView.as_view(), name='edit_comment'),
    path('posts/<int:post_id>/delete_comment/<int:comment_id>/', CommentDeleteView.as_view(), name='delete_comment'),
    # 3. Профили
    path('profile/edit/', ProfileUpdateView.as_view(), name='edit_profile'),
    path('profile/<str:username>/', ProfileDetailView.as_view(), name='profile'),
]
