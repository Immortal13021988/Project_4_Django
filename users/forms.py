from django import forms
from django.contrib.auth.forms import UserCreationForm

from users.models import User


class CustomUserCreationForm(UserCreationForm):
    # phone_number = forms.CharField(
    #     max_length=15,
    #     help_text="Введите номер телефона",
    #     required=False)
    username = forms.CharField(max_length=15, required=True)


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for fild_name, fild in self.fields.items():
            fild.widget.attrs["class"] = "form-control"
            self.fields["username"].label = "Ваше имя"
            self.fields["password1"].label = "Придумайте пароль"
            self.fields["password2"].label = "Подтверждение пароля"

            self.fields["password1"].help_text = "Пароль должен содержать не менее 8 символов."
            self.fields["password2"].help_text = "Введите пароль повторно."
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

