from django.urls import path

from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.index, name='index'),
    # Создание и редактирование обрабатываются отдельными функциями.
    path('posts/create/', views.create_post, name='create_post'),
    # Можно лучше:
    # В будущем у нас могут появиться еще маршруты использующие `id`,
    # лучше сразу дать имя `post_id`, чтобы не запутаться.
    path(
        'posts/<int:post_id>/',
        views.post_detail,
        name='post_detail',
    ),
    path(
        'posts/<int:post_id>/edit/',
        views.edit_post,
        name='edit_post',
    ),
    path(
        'posts/<int:post_id>/delete/',
        views.delete_post,
        name='delete_post',
    ),
    # Маршруты комментариев: добавление, редактирование и удаление.
    path(
        'posts/<int:post_id>/comment/',
        views.add_comment,
        name='add_comment',
    ),
    path(
        'posts/<int:post_id>/edit_comment/<int:comment_id>/',
        views.edit_comment,
        name='edit_comment',
    ),
    path(
        'posts/<int:post_id>/delete_comment/<int:comment_id>/',
        views.delete_comment,
        name='delete_comment',
    ),
    path(
        'category/<slug:category_slug>/',
        views.category_posts,
        name='category_posts',
    ),
    # Публичный профиль по логину и форма редактирования своего профиля.
    path(
        'profile/<str:username>/',
        views.profile,
        name='profile',
    ),
    path(
        'edit_profile/',
        views.edit_profile,
        name='edit_profile',
    ),
]
