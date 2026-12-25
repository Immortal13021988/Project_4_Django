from django import forms
from django.core.exceptions import ValidationError
from django.forms import BooleanField

from mailingservice.models import Client, Massage


STOP_WORDS = ["казино", "криптовалюта", "крипта", "биржа", "дешево", "бесплатно", "обман", "полиция", "радар"]


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ("first_name", "last_name", "email", "comment",)

    def __init__(self, *args, **kwargs):
        super(ClientForm, self).__init__(*args, **kwargs)

        for fild_name, fild in self.fields.items():  # этот вариант, что бы побыстрому сделать нормально-читаемые формы
            if isinstance(fild, BooleanField):
                fild.widget.attrs["class"] = "form-check-input"
            else:
                fild.widget.attrs["class"] = "form-control"

        self.fields["email"].widget.attrs.update({
            "placeholder": "Введите адрес электронной почты"
        })
        self.fields["first_name"].widget.attrs.update({
            "placeholder": "Введите имя"
        })
        self.fields["last_name"].widget.attrs.update({
            "placeholder": "Введите фамилию"
        })
        self.fields["comment"].widget.attrs.update({
            "placeholder": "Напишите комментарий"
        })

    # def clean_price(self):
    #     price = self.cleaned_data.get('price')
    #     if price and price < 0:
    #         raise ValidationError('Цена не может быть отрицательной. Введите другое значение.')
    #     return price

    # def clean_photo(self):
    #     photo = self.cleaned_data.get('photo')
    #     if photo:
    #         if photo.file.content_type not in ['photo/jpeg', 'photo/png']:
    #             raise ValidationError('Формат изображения должен быть JPEG или PNG.')
    #         if photo.size > 5 * 1024 * 1024:
    #             raise ValidationError('Размер изображения не должен превышать 5 МБ.')
    #     return photo

    # def clean(self):
    #     cleaned_data = super().clean()
    #     name = cleaned_data.get("name")
    #     description = cleaned_data.get("description")
    #     for word in STOP_WORDS:
    #         if name and description and word in name.lower():
    #             self.add_error("name", f"Название не может содержать слово: {word.upper()}")
    #         elif name and description and word in description.lower():
    #             self.add_error("description", f"Название не может содержать слово: {word.upper()}")

    def clean_first_name(self):
        first_name = self.cleaned_data.get("first_name")
        for word in STOP_WORDS:
            if first_name and word in first_name.lower():
                self.add_error("first_name", f"Название не может содержать слово: {word.upper()}")
        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data.get("last_name")
        for word in STOP_WORDS:
            if last_name and word in last_name.lower():
                self.add_error("last_name", f"Название не может содержать слово: {word.upper()}")
        return last_name


class MassageForm(forms.ModelForm):
    class Meta:
        model = Massage
        fields = ("topic_massage", "body_massage",)

    def __init__(self, *args, **kwargs):
        super(MassageForm, self).__init__(*args, **kwargs)

        for fild_name, fild in self.fields.items():  # этот вариант, что бы побыстрому сделать нормально-читаемые формы
            if isinstance(fild, BooleanField):
                fild.widget.attrs["class"] = "form-check-input"
            else:
                fild.widget.attrs["class"] = "form-control"

        self.fields["topic_massage"].widget.attrs.update({
            "placeholder": "Укажите тему"
        })
        self.fields["body_massage"].widget.attrs.update({
            "placeholder": "Введите текст сообщения"
        })

    def clean_topic_massage(self):
        topic_massage = self.cleaned_data.get("topic_massage")
        for word in STOP_WORDS:
            if topic_massage and word in topic_massage.lower():
                self.add_error("topic_massage", f"Тема не может содержать слово: {word.upper()}")
        return topic_massage

    def clean_body_massage(self):
        body_massage = self.cleaned_data.get("body_massage")
        for word in STOP_WORDS:
            if body_massage and word in body_massage.lower():
                self.add_error("body_massage", f"Сообщение может содержать слово: {word.upper()}")
        return body_massage
