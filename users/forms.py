from django import forms
from django.contrib.auth.forms import UserCreationForm

from users.models import User


class CustomUserCreationForm(UserCreationForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs["class"] = "form-control"

        self.fields["first_name"].label = "Ваше имя"
        self.fields["first_name"].required = False
        self.fields["password1"].label = "Придумайте пароль"
        self.fields["password2"].label = "Подтверждение пароля"
        self.fields["password1"].help_text = "Пароль должен содержать не менее 8 символов."
        self.fields["password2"].help_text = "Введите пароль повторно."

    class Meta:
        model = User
        fields = ("first_name", "email", "password1", "password2")

