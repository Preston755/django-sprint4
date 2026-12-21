from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
# Можно лучше:
# При использовании часового пояса отличного от UTC, будет
# выскакивать warning, поэтому лучше заменить время на это
# from django.utils import timezone и использовать timezone вместо datetime.
from django.utils.timezone import now
from django.views.decorators.http import require_POST

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Post, User


def select_posts(posts):
    # Общая загрузка связанных моделей без отдельных запросов для постов.
    return posts.select_related('author', 'category', 'location')


# Надо исправить:
# Вызов now() на уровне модуля недопустим.
# POSTS = Post.objects.filter(..., pub_date__lt=now(),) Так делать нельзя.
# NOW = now()
# Надо исправить:
# Выносим повторяющийся код в функцию.
# Можно лучше:
# Можно рассказать про менеджеры моделей и queryset и вынести туда.
def filter_visible_posts(posts, *, user=None):
    # Можно лучше: Тут может быть queryset, а может быть Post.objects,
    # лучше так, как тут, но нужно рассказать про эту версию.
    # Q объединяет три условия видимости публикации через логическое И.
    conditions = Q(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )

    # Через ИЛИ добавляем собственные посты пользователя:
    # автор видит даже отложенные и снятые с публикации записи.
    if user is not None and user.is_authenticated:
        conditions |= Q(author=user)

    # Можно лучше:
    # Студенты проходили в теории оптимизацию запросов, напоминаем им об этом.
    # https://django.fun/tutorials/select_related-i-prefetch_related-v-django/
    return posts.filter(conditions)


def count_comments(posts):
    # Подсчитываем количество комментариев у каждой публикации.
    return posts.annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date', '-id')


def paginate_posts(request, posts):
    # На каждой странице не более POSTS_BY_PAGE публикаций.
    # get_page обрабатывает некорректный номер страницы без ошибки.
    paginator = Paginator(posts, POSTS_BY_PAGE)
    return paginator.get_page(request.GET.get('page'))


def index(request):
    # Надо исправить:
    # Тут чаще всего есть и сортировка и срез 5 постов, убираем сортировку
    # в модель, а срез в константу.
    # В финальной версии вместо среза используется пагинация.
    posts = filter_visible_posts(Post.objects)
    posts = select_posts(posts)
    posts = count_comments(posts)

    context = {
        'page_obj': paginate_posts(request, posts),
    }
    return render(request, 'blog/index.html', context)


def get_post(request, post_id):
    # Надо исправить:
    # Тут студенты часто в get_object_or_404 вставляют еще и filter,
    # объясняем им, что шорткат может принимать так же несколько аргументов.
    # Надо исправить:
    # ВНИМАНИЕ! Студенты любят писать тут .values(), он тут не нужен,
    # обсуждение тут https://app.pachca.com/chats?thread_id=1960571
    # Ищем доступный пост по первичному ключу; иначе возвращаем 404.
    posts = filter_visible_posts(Post.objects, user=request.user)
    posts = select_posts(posts)

    return get_object_or_404(posts, pk=post_id)


def render_post(request, post, form):
    # Общий шаблон для просмотра поста и ошибок отправки комментария.
    context = {
        'post': post,
        'form': form,
        # Загружаем комментарии вместе с авторами без запроса на каждого.
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


def post_detail(request, post_id):
    # На странице поста показываем пустую форму нового комментария.
    post = get_post(request, post_id)
    return render_post(request, post, CommentForm())


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )

    # Можно лучше:
    # Напоминаем, что достать посты можно из категории, используя related_name.
    posts = filter_visible_posts(category.posts)
    posts = select_posts(posts)
    posts = count_comments(posts)

    # Надо исправить:
    # Фильтрация по категории должна происходить по объекту, а не по слагу.
    context = {
        'category': category,
        'page_obj': paginate_posts(request, posts),
    }
    return render(request, 'blog/category.html', context)


def profile(request, username):
    user = get_object_or_404(User, username=username)

    # Владелец профиля видит все свои записи, гости — только опубликованные.
    posts = user.posts.all()

    if request.user != user:
        posts = filter_visible_posts(posts)

    posts = select_posts(posts)
    posts = count_comments(posts)

    context = {
        'profile': user,
        'page_obj': paginate_posts(request, posts),
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    # instance указывает, что изменяем текущего пользователя, а не создаём.
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )

    # При GET отображаем форму, при корректном POST сохраняем данные.
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=form.instance.username)

    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    # POST содержит поля формы, FILES — загруженные файлы.
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
    )

    if form.is_valid():
        # Получаем объект без записи в БД, чтобы сначала назначить автора.
        publication = form.save(commit=False)
        publication.author = request.user
        publication.save()

        # После создания открываем профиль автора.
        return redirect('blog:profile', username=request.user.username)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    publication = get_object_or_404(Post, pk=post_id)

    # Редактирование разрешено только автору публикации.
    if publication.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

    # instance позволяет обновить существующую запись вместо создания новой.
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=publication,
    )

    if form.is_valid():
        form.save()

        # После редактирования открываем обновлённую публикацию.
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    # Удалить публикацию может только её автор.
    post = get_object_or_404(Post, pk=post_id)

    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        # Удаляем только после POST-подтверждения, а при GET показываем форму.
        post.delete()

        # После удаления возвращаемся к оставшимся постам автора.
        return redirect('blog:profile', username=request.user.username)

    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


# Добавлять комментарии могут только авторизованные пользователи по POST.
@login_required
@require_POST
def add_comment(request, post_id):
    post = get_post(request, post_id)
    form = CommentForm(request.POST)

    if form.is_valid():
        # Назначаем автора и связываем комментарий с конкретным постом.
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()

        return redirect('blog:post_detail', post_id=post_id)

    return render_post(request, post, form)


def get_post_comment(request, post_id, comment_id):
    # Ищем комментарий только в доступной пользователю публикации.
    post = get_post(request, post_id)
    return get_object_or_404(post.comments, pk=comment_id)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_post_comment(request, post_id, comment_id)

    # Чужой комментарий редактировать нельзя: возвращаемся к посту.
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

    # instance загружает старый текст для редактирования.
    form = CommentForm(
        request.POST if request.method == 'POST' else None,
        instance=comment,
    )

    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)

    context = {
        'form': form,
        'comment': comment,
    }
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    # Проверяем доступность поста и принадлежность комментария автору.
    comment = get_post_comment(request, post_id, comment_id)

    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        # GET показывает подтверждение, POST удаляет комментарий.
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(
        request,
        'blog/comment.html',
        {'comment': comment},
    )
