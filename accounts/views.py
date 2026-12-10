from django.contrib.auth.models import User
from django.shortcuts import redirect, render


def register(request):
    if request.user.is_authenticated:
        return redirect('recipe_list')

    errors = []
    username = ''
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if len(username) < 3:
            errors.append('Имя пользователя должно быть не короче 3 символов.')
        if len(User.objects.filter(username=username)) > 0:
            errors.append('Такое имя пользователя уже занято.')
        if len(password1) < 8:
            errors.append('Пароль должен быть не короче 8 символов.')
        if password1 != password2:
            errors.append('Пароли не совпадают.')

        if len(errors) == 0:
            User.objects.create_user(username=username, password=password1)
            return redirect('login')

    return render(request, 'accounts/register.html', {
        'errors': errors,
        'username': username,
    })
