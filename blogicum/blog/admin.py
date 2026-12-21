from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db.models import Count

from core.constants import ADMIN_POSTS_BY_PAGE
from .models import Category, Comment, Location, Post, User


admin.site.unregister(User)
# Можно лучше:
# Так же можно рассказать, как убрать раздел групп, из админки,
# нужно импортировать её и выполнить следующий код:
# В этой версии сохраняем стандартный раздел групп пользователей.


# Можно лучше:
# Можно рассказать студентам об админке пользователя, что
# admin.ModelAdmin не подходит для модели User и нужно использовать
# UserAdmin из django.contrib.auth.admin, можно импортировать его
# как as BaseUserAdmin, тогда в ней будут возможности стандартной админки
# пользователя + мы сможем её изменять и выводить свои поля к примеру
# кол-во постов у пользователя.
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'id', 'username', 'email',
        'first_name', 'last_name', 'posts_count',
    )
    search_fields = ('username', 'email')
    list_filter = ('username', 'email')
    # Можно рассказать как указать другое поле для ссылки на объект,
    # а не первое в list_display, а то и несколько полей, вдь это перечисление.
    list_display_links = ('username', 'id')
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name')}),
    )

    def get_queryset(self, request):
        # Считаем посты каждого пользователя в общем запросе, а не по одному.
        return super().get_queryset(request).annotate(
            posts_total=Count('posts')
        )

    # Можно лучше:
    # Для того чтобы изменить описание можно использовать декоратор
    # ordering позволяет сортировать список по рассчитанному числу постов.
    @admin.display(description='Постов у пользователя', ordering='posts_total')
    def posts_count(self, obj):
        return obj.posts_total


# Можно лучше:
# Можно рассказать о декораторе для регистрации админок.
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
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
    search_fields = ('name',)
    list_display = ('pk', 'name', 'is_published', 'created_at')
    # Название места можно изменять прямо в списке админки.
    list_editable = ('name', 'is_published')
    list_filter = ('created_at',)
    empty_value_display = '-пусто-'


# Можно лучше:
# Можно написать полноценные классы ModelAdmin.
#
# Надо исправить:
# Все (Category, Location, Post) модели должны быть зарегистрированы.
# В финальной версии также регистрируем модель комментариев.
admin.site.register(Comment)
