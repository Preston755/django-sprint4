from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from django.views.decorators.http import require_POST

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Post, User


def select_posts(posts):
    # Загружаем связанные модели одним запросом.
    return posts.select_related('author', 'category', 'location')


def filter_visible_posts(posts, *, user=None):
    conditions = Q(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )

    # Автор может просматривать все свои публикации.
    if user is not None and user.is_authenticated:
        conditions |= Q(author=user)

    return posts.filter(conditions)


def count_comments(posts):
    return posts.annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date', '-id')


def paginate_posts(request, posts):
    paginator = Paginator(posts, POSTS_BY_PAGE)
    return paginator.get_page(request.GET.get('page'))


def index(request):
    posts = filter_visible_posts(Post.objects)
    posts = select_posts(posts)
    posts = count_comments(posts)

    context = {
        'page_obj': paginate_posts(request, posts),
    }
    return render(request, 'blog/index.html', context)


def get_post(request, post_id):
    posts = filter_visible_posts(Post.objects, user=request.user)
    posts = select_posts(posts)

    return get_object_or_404(posts, pk=post_id)


def render_post(request, post, form):
    context = {
        'post': post,
        'form': form,
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


def post_detail(request, post_id):
    post = get_post(request, post_id)
    return render_post(request, post, CommentForm())


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )

    posts = filter_visible_posts(category.posts)
    posts = select_posts(posts)
    posts = count_comments(posts)

    context = {
        'category': category,
        'page_obj': paginate_posts(request, posts),
    }
    return render(request, 'blog/category.html', context)


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)

    # Владелец профиля видит все свои публикации.
    posts = profile_user.posts.all()

    if request.user != profile_user:
        posts = filter_visible_posts(posts)

    posts = select_posts(posts)
    posts = count_comments(posts)

    context = {
        'profile': profile_user,
        'page_obj': paginate_posts(request, posts),
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )

    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=form.instance.username)

    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
    )

    if form.is_valid():
        # Назначаем автора перед сохранением публикации.
        publication = form.save(commit=False)
        publication.author = request.user
        publication.save()

        return redirect('blog:profile', username=request.user.username)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    publication = get_object_or_404(Post, pk=post_id)

    if publication.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=publication,
    )

    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)

    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_post(request, post_id)
    form = CommentForm(request.POST)

    if form.is_valid():
        # Связываем комментарий с публикацией и автором.
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()

        return redirect('blog:post_detail', post_id=post_id)

    return render_post(request, post, form)


def get_post_comment(request, post_id, comment_id):
    post = get_post(request, post_id)
    return get_object_or_404(post.comments, pk=comment_id)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_post_comment(request, post_id, comment_id)

    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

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
    comment = get_post_comment(request, post_id, comment_id)

    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(
        request,
        'blog/comment.html',
        {'comment': comment},
    )
