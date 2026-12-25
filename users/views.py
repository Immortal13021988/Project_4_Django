from django.http import HttpResponseGone
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import CustomUserCreationForm


class RegisterView(CreateView):
    template_name = 'users/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('users:login')


def contacts(request):
    if request.method == "POST":
        return HttpResponseGone("Данные успешно получены!")
    return render(request, "users/contacts.html")
