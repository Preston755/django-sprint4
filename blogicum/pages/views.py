from django.shortcuts import render
from django.views.generic import TemplateView


class About(TemplateView):
    # TemplateView отображает статичный шаблон без отдельной FBV.
    template_name = 'pages/about.html'


class Rules(TemplateView):
    # Страница правил также реализована через CBV.
    template_name = 'pages/rules.html'


def csrf_failure(request, reason=''):
    # Возвращаем свой шаблон и соответствующий HTTP-статус ошибки.
    return render(request, 'pages/403csrf.html', status=403)


def page_not_found(request, exception):
    # Страница для отсутствующего ресурса.
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    # Страница внутренней ошибки сервера.
    return render(request, 'pages/500.html', status=500)
