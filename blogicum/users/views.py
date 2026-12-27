from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import DetailView, UpdateView

from core.constants import POSTS_BY_PAGE
from blog.models import Post
from core.utils import get_annotated_posts

User = get_user_model()


class ProfileView(DetailView):
    model = Post,
    template_name = 'blog/profile.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        return get_object_or_404(User, username=self.kwargs['username'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user == self.object:
            posts = Post.objects.select_related(
                'category', 'location', 'author'
            ).filter(author=self.object)
        else:
            posts = Post.published_posts.filter(author=self.object)

        posts = get_annotated_posts(posts)
        paginator = Paginator(posts, POSTS_BY_PAGE)
        context['page_obj'] = paginator.get_page(self.request.GET.get('page'))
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
