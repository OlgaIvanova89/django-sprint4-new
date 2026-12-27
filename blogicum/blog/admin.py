from django.contrib import admin

from .models import Category, Comment, Location, Post


admin.site.empty_value_display = 'Не задано'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'slug', 'is_published', 'created_at',
    )
    list_editable = ('is_published',)
    search_fields = (
        'title', 'slug',
    )


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'is_published', 'created_at',
    )
    list_editable = ('is_published',)
    search_fields = ('name',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'text',
        'pub_date',
        'author',
        'category',
        'location',
        'is_published',
        'created_at',
    )
    list_editable = (
        'is_published', 'category',
    )
    search_fields = (
        'title', 'text',
    )
    list_filter = (
        'category', 'is_published',
    )
    list_display_links = ('title',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'post',
        'author',
        'text',
        'created_at',
    )
    list_editable = ('text', )
    search_fields = ('author', 'post', )
