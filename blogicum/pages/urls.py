from django.urls import path

from . import views

app_name = 'pages'

urlpatterns = [
    # as_view превращает класс в вызываемый обработчик запроса.
    path('about/', views.About.as_view(), name='about'),
    path('rules/', views.Rules.as_view(), name='rules'),
]
