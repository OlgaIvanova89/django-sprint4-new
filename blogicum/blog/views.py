from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, UpdateView

from core.constants import POSTS_BY_PAGE
from core.utils import get_annotated_posts
from .forms import CommentForm, PostForm
from .models import Category, Comment, Post


def index(request):
    posts = get_annotated_posts(Post.published_posts.all())
    paginator = Paginator(posts, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {'page_obj': page_obj}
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
    paginator = Paginator(posts, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'blog/category.html', context)


def post_detail(request, post_id):
    post = get_object_or_404(
        Post.objects.select_related('category', 'location', 'author'),
        pk=post_id,
    )
    if post.author != request.user:
        post = get_object_or_404(
            Post.published_posts,
            pk=post_id
        )
    if post.author != request.user:
        post = get_object_or_404(Post.published_posts, pk=post_id)

    context = {
        'post': post,
        'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


class CommentMixin:
    model = Comment
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Comment,
            pk=self.kwargs['comment_id'],
            post_id=self.kwargs['post_id'],
        )


class CommentReverseMixin():
    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.kwargs['post_id']}
        )


class PostMixin:
    model = Post
    template_name = 'blog/create.html'


class PostAuthorMixin(UserPassesTestMixin):
    def test_func(self):
        return self.get_object().author == self.request.user

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        return redirect('blog:post_detail', post_id=self.kwargs['post_id'])


class ProfileReverseMixin:
    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username}
        )


class PostCreateView(
    LoginRequiredMixin,
    PostMixin,
    ProfileReverseMixin,
    CreateView
):
    form_class = PostForm

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdateView(
    LoginRequiredMixin,
    PostAuthorMixin,
    PostMixin,
    UpdateView
):
    form_class = PostForm
    pk_url_kwarg = 'post_id'

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.object.pk}
        )


class PostDeleteView(
    LoginRequiredMixin,
    PostAuthorMixin,
    PostMixin,
    ProfileReverseMixin,
    DeleteView
):
    pk_url_kwarg = 'post_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = PostForm(instance=self.object)
        return context


class CommentCreateView(
    LoginRequiredMixin,
    CommentMixin,
    CommentReverseMixin,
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
    PostAuthorMixin,
    CommentMixin,
    CommentReverseMixin,
    UpdateView
):
    form_class = CommentForm


class CommentDeleteView(
    LoginRequiredMixin,
    PostAuthorMixin,
    CommentMixin,
    CommentReverseMixin,
    DeleteView
):
    pass
