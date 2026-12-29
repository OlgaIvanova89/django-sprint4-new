from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from . import mixins
from core.constants import POSTS_BY_PAGE
from core.utils import get_annotated_posts
from .forms import CommentForm, PostForm
from .models import Category, Comment, Post

User = get_user_model()


def make_paginator(request, posts):
    paginator = Paginator(posts, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    return page_obj


def index(request):
    posts = get_annotated_posts(Post.published_posts.all())
    context = {'page_obj': make_paginator(request, posts)}
    return render(request, 'blog/index.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )

    posts = get_annotated_posts(
        category.posts(manager='published_posts').all()
    )
    context = {
        'category': category,
        'page_obj': make_paginator(request, posts),
    }
    return render(request, 'blog/category.html', context)


def post_detail(request, post_id):
    post = get_object_or_404(
        Post.objects.select_related('category', 'location', 'author'),
        pk=post_id,
    )
    is_published = (
        post.is_published
        and post.pub_date <= timezone.now()
        and post.category.is_published
    )

    if post.author != request.user and not is_published:
        raise Http404('Пост не найден.')

    context = {
        'post': post,
        'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


class PostCreateView(
    LoginRequiredMixin,
    mixins.ProfileReverseMixin,
    CreateView
):
    model = Post
    template_name = 'blog/create.html'
    form_class = PostForm

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdateView(
    LoginRequiredMixin,
    mixins.PostAuthorMixin,
    UpdateView
):
    model = Post
    template_name = 'blog/create.html'
    form_class = PostForm
    pk_url_kwarg = 'post_id'

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.object.pk}
        )


class PostDeleteView(
    LoginRequiredMixin,
    mixins.PostAuthorMixin,
    mixins.ProfileReverseMixin,
    DeleteView
):
    model = Post
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = PostForm(instance=self.object)
        return context


class CommentCreateView(
    LoginRequiredMixin,
    mixins.CommentMixin,
    CreateView
):
    model = Comment
    form_class = CommentForm

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        return super().form_valid(form)


class CommentUpdateView(
    LoginRequiredMixin,
    mixins.PostAuthorMixin,
    mixins.CommentMixin,
    UpdateView
):
    form_class = CommentForm


class CommentDeleteView(
    LoginRequiredMixin,
    mixins.PostAuthorMixin,
    mixins.CommentMixin,
    DeleteView
):
    pass


class ProfileView(ListView):
    model = Post
    template_name = 'blog/profile.html'
    context_object_name = 'profile'
    paginate_by = POSTS_BY_PAGE

    def get_author(self):
        username = self.kwargs['username']
        if (
            self.request.user.is_authenticated
            and self.request.user.username == username
        ):
            return self.request.user
        return get_object_or_404(User, username=username)

    def get_queryset(self):
        author = self.get_author()
        queryset = Post.objects.select_related(
            'author', 'category', 'location'
        ).filter(author=author)

        if self.request.user != author:
            queryset = queryset.filter(
                is_published=True,
                category__is_published=True,
                pub_date__lte=timezone.now(),
            )

        return get_annotated_posts(queryset)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = self.get_author()
        return context


class ProfileEditView(LoginRequiredMixin, UpdateView):
    model = User
    fields = ('first_name', 'last_name', 'username', 'email')
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse_lazy(
            'blog:profile',
            kwargs={'username': self.request.user.username},
        )
