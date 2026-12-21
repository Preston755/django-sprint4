from django import forms

from .models import Comment, Post, User


class ProfileForm(forms.ModelForm):
    # Разрешаем пользователю менять только перечисленные данные профиля.

    class Meta:
        model = User
        fields = (
            'first_name',
            'last_name',
            'username',
            'email',
        )


class PostForm(forms.ModelForm):
    # Общая форма создания и редактирования поста, включая изображение.

    class Meta:
        model = Post
        fields = (
            'title',
            'text',
            'pub_date',
            'location',
            'category',
            'image',
        )
        # Виджет позволяет выбирать дату и время в браузере.
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'},
            ),
        }


class CommentForm(forms.ModelForm):
    # Пользователь вводит только текст; автора и пост назначает view.

    class Meta:
        model = Comment
        fields = ('text',)
