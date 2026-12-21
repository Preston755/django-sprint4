from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.forms import UserCreationForm
from django.urls import include, path, reverse_lazy
from django.views.generic import CreateView


urlpatterns = [
    path('admin/', admin.site.urls),
    path('pages/', include('pages.urls', namespace='pages')),
    # CreateView создаёт пользователя через встроенную форму регистрации.
    path(
        'auth/registration/',
        CreateView.as_view(
            template_name='registration/registration_form.html',
            form_class=UserCreationForm,
            # После регистрации переходим на страницу входа.
            success_url=reverse_lazy('login'),
        ),
        name='registration',
    ),
    # Готовые маршруты Django для входа, выхода и управления паролем.
    path('auth/', include('django.contrib.auth.urls')),
    # Можно лучше:
    # Объяснить, что чтобы случайно не затереть стандартные урлы - наши
    # нужно перенести в конец
    # Надо исправить:
    # Урлы приложения blog подключаются именно таким образом и никак иначе.
    path('', include('blog.urls', namespace='blog')),
]

# Обработчики ошибок 404 и 500 вместо стандартных страниц Django.
handler404 = 'pages.views.page_not_found'
handler500 = 'pages.views.server_error'

# В режиме разработки Django раздаёт загруженные изображения.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
