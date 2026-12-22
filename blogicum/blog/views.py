from django.shortcuts import get_object_or_404, render
from django.views.generic import DetailView
from django.contrib.auth import get_user_model
from django.views.generic.edit import UpdateView
from django.contrib.auth.forms import UserChangeForm
from django.urls import reverse_lazy
from django.core.paginator import Paginator
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.utils import timezone
from .forms import PostForm
from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import redirect
from django.urls import reverse
from .forms import CommentForm
from .models import Post, Comment
from django.views.generic.edit import DeleteView

User = get_user_model()
# Можно лучше:
# При использовании часового пояса отличного от UTC, будет
# выскакивать warning, поэтому лучше заменить время на это
# from django.utils import timezone и использовать timezone вместо datetime.
from django.utils.timezone import now

from core.constants import POSTS_BY_PAGE
from .models import Category, Post
class OnlyAuthorMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.author == self.request.user

    def handle_no_permission(self):
        # Если это не автор, перенаправляем на страницу просмотра этого поста
        obj = self.get_object()
        return redirect('blog:post_detail', post_id=obj.id)

# Надо исправить:
# Вызов now() на уровне модуля недопустим.
# POSTS = Post.objects.filter(..., pub_date__lt=now(),) Так делать нельзя.
# NOW = now()

# Надо исправить:
# Выносим повторяющийся код в функцию.
# Можно лучше:
# Можно рассказать про менеджеры моделей и queryset и вынести туда.
def filtered_select_posts(posts):
    # Можно лучше: Тут может быть queryset, а может быть Post.objects,
    # лучше так, как тут, но нужно рассказать про эту версию.
    # Можно лучше:
    # Студенты проходили в теории оптимизацию запросов, напоминаем им об этом.
    # https://django.fun/tutorials/select_related-i-prefetch_related-v-django/
    return posts.select_related(
        'author', 'category', 'location'
    ).filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )


def index(request):
    # Твой код получения постов (оставляем как есть)
    post_list = filtered_select_posts(Post.objects)
    
    # --- НАЧАЛО ПАГИНАЦИИ ---
    paginator = Paginator(post_list, 10) # 10 постов на страницу
    page_number = request.GET.get('page') # Получаем номер страницы из URL (?page=2)
    page_obj = paginator.get_page(page_number) # Получаем нужную страницу (если номера нет - вернет 1-ю)
    
    # Передаем в шаблон page_obj вместо post_list
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def post_detail(request, post_id):
    # Ищем пост вручную (без get_object_or_404)
    post = Post.objects.filter(id=post_id).first()
    
    # Если поста нет — показываем красивую 404
    if not post:
        return render(request, 'pages/404.html', status=404)
    
    # Проверка для отложенных или скрытых постов (если смотрит не автор)
    if (not post.is_published or post.pub_date > timezone.now() or not post.category.is_published) and request.user != post.author:
        return render(request, 'pages/404.html', status=404)
        
    form = CommentForm()
    
    context = {
        'post': post,
        'form': form,
        'comments': post.comments.all()
    }
    return render(request, 'blog/detail.html', context)
def category_posts(request, category_slug):
    # Ищем категорию вручную, без get_object_or_404
    category = Category.objects.filter(slug=category_slug, is_published=True).first()
    
    # Если категории нет или она скрыта — рендерим красивую 404
    if not category:
        return render(request, 'pages/404.html', status=404)
    
    post_list = filtered_select_posts(category.posts)
    
    # --- НАЧАЛО ПАГИНАЦИИ ---
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'blog/category.html', {
        'page_obj': page_obj,
        'category': category
    })
class ProfileDetailView(DetailView):
    model = User
    template_name = 'blog/profile.html'
    context_object_name = 'profile'
    slug_field = 'username'
    slug_url_kwarg = 'username'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Если смотрит сам автор - показываем ВСЕ посты. Если другой - только опубликованные.
        if self.request.user == self.object:
            posts = Post.objects.filter(author=self.object).order_by('-pub_date')
        else:
            posts = filtered_select_posts(Post.objects.filter(author=self.object))
            
        from django.core.paginator import Paginator
        paginator = Paginator(posts, 10)
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context['page_obj'] = page_obj
        return context
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User 
    form_class = UserChangeForm 
    template_name = 'blog/user.html' 
    success_url = reverse_lazy('blog:index') 

    def get_object(self, queryset=None):
        return self.request.user
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        # is_published берется из формы (чекбокс)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('blog:profile', kwargs={'username': self.request.user.username})

    def get_success_url(self):
        # После успешного создания перенаправляем на профиль автора
        return reverse_lazy('blog:profile', kwargs={'username': self.request.user.username})
from django.views.generic.edit import UpdateView

class PostUpdateView(OnlyAuthorMixin, UpdateView):
    model = Post
    form_class = PostForm # Используем ту же форму, что и для создания
    template_name = 'blog/create.html' # Тот же шаблон
    pk_url_kwarg = 'post_id' # Указываем, что ID поста в URL называется post_id

    def get_success_url(self):
        # После редактирования перекидываем на страницу этого поста
        return reverse('blog:post_detail', kwargs={'post_id': self.object.id})
def add_comment(request, post_id):
    if not request.user.is_authenticated:
        return redirect('login')

    post = Post.objects.filter(id=post_id).first()
    if not post:
        return render(request, 'pages/404.html', status=404)

    if (not post.is_published or post.pub_date > timezone.now() or not post.category.is_published) and request.user != post.author:
        return render(request, 'pages/404.html', status=404)

    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)

    comments = post.comments.all()
    return render(request, 'blog/detail.html', {'post': post, 'form': form, 'comments': comments})
from django.views.generic.edit import UpdateView
from django.urls import reverse

class CommentUpdateView(UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.object.post.id})
    
    # Проверка, что редактирует именно автор
    def dispatch(self, request, *args, **kwargs):
        comment = self.get_object()
        if comment.author != request.user:
            return redirect('blog:post_detail', post_id=comment.post.id)
        return super().dispatch(request, *args, **kwargs)
        def get_object(self, queryset=None):
        # Берем комментарий, у которого id=comment_id и post_id=post_id из URL
            return get_object_or_404(Comment, id=self.kwargs.get('comment_id'), post_id=self.kwargs.get('post_id'))
class PostDeleteView(OnlyAuthorMixin, DeleteView):
    model = Post
    template_name = 'blog/detail.html'
    pk_url_kwarg = 'post_id'
    success_url = reverse_lazy('blog:index')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['post'] = self.object
        # ВАЖНО: шаблон detail.html ожидает форму для подтверждения (кнопку).
        # DeleteView создает эту форму автоматически, но нам нужно передать её в контекст.
        # Обычно она называется 'form'. Давай убедимся, что она есть.
        return context
class CommentDeleteView(OnlyAuthorMixin, DeleteView):
    model = Comment
    template_name = 'blog/comment.html' # Используем шаблон комментария
    pk_url_kwarg = 'comment_id'
    
    def get_success_url(self):
        # После удаления возвращаем на страницу поста
        return reverse('blog:post_detail', kwargs={'post_id': self.object.post.id})

    # Переопределяем метод, чтобы передать комментарий в контекст (шаблон comment.html его ждет)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment'] = self.object
        return context
        def get_object(self, queryset=None):
        # Берем комментарий, у которого id=comment_id и post_id=post_id из URL
            return get_object_or_404(Comment, id=self.kwargs.get('comment_id'), post_id=self.kwargs.get('post_id'))