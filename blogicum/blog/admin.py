from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db.models import Count

from core.constants import ADMIN_POSTS_BY_PAGE
from .models import Category, Comment, Location, Post, User


@admin.action(
    description='Опубликовать выбранные объекты',
    permissions=('change',),
)
def publish(modeladmin, request, queryset):
    count = queryset.update(is_published=True)
    modeladmin.message_user(request, f'Опубликовано объектов: {count}')


@admin.action(
    description='Снять выбранные объекты с публикации',
    permissions=('change',),
)
def unpublish(modeladmin, request, queryset):
    count = queryset.update(is_published=False)
    modeladmin.message_user(request, f'Снято с публикации: {count}')


admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'id', 'username', 'email',
        'first_name', 'last_name', 'posts_count',
    )
    search_fields = ('username', 'email')
    list_display_links = ('username', 'id')

    def get_queryset(self, request):
        # Подсчитываем количество постов каждого пользователя.
        return super().get_queryset(request).annotate(
            posts_total=Count('posts')
        )

    @admin.display(description='Постов у пользователя', ordering='posts_total')
    def posts_count(self, obj):
        return obj.posts_total


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    actions = (publish, unpublish)
    search_fields = ('text',)
    list_display = (
        'id', 'title', 'author', 'text', 'category',
        'pub_date', 'location', 'is_published', 'created_at',
    )
    list_display_links = ('title',)
    list_editable = ('category', 'is_published', 'location')
    list_per_page = ADMIN_POSTS_BY_PAGE
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    actions = (publish, unpublish)
    search_fields = ('title',)
    list_display = (
        'pk', 'title', 'description',
        'slug', 'is_published', 'created_at',
    )
    list_editable = ('slug', 'is_published')
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    actions = (publish, unpublish)
    search_fields = ('name',)
    list_display = ('pk', 'name', 'is_published', 'created_at')
    list_editable = ('name', 'is_published')
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'


admin.site.register(Comment)
