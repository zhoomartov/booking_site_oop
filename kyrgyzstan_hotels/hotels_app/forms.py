from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import UserProfile, Booking, Review
from django.core.exceptions import ValidationError
from datetime import date


class RegisterForm(UserCreationForm):
    """Форма регистрации"""
    email = forms.EmailField(required=True, label='Email')
    phone = forms.CharField(required=False, label='Телефон')

    class Meta:
        model = UserProfile
        fields = ['username', 'email', 'phone', 'first_name', 'last_name', 'password1', 'password2']
        labels = {
            'username': 'Имя пользователя',
            'first_name': 'Имя',
            'last_name': 'Фамилия',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-input'})


class LoginForm(AuthenticationForm):
    """Форма входа"""
    username = forms.CharField(label='Имя пользователя', widget=forms.TextInput(attrs={'class': 'form-input'}))
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={'class': 'form-input'}))


class ProfileEditForm(forms.ModelForm):
    """Форма редактирования профиля"""

    class Meta:
        model = UserProfile
        fields = ['first_name', 'last_name', 'email', 'phone', 'birth_date', 'bio', 'avatar']
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Email',
            'phone': 'Телефон',
            'birth_date': 'Дата рождения',
            'bio': 'О себе',
            'avatar': 'Аватар',
        }
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-input'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'class': 'form-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field != 'avatar':
                self.fields[field].widget.attrs.update({'class': 'form-input'})


class BookingForm(forms.ModelForm):
    """Форма бронирования"""

    class Meta:
        model = Booking
        fields = ['check_in', 'check_out', 'guests_count', 'special_requests']
        labels = {
            'check_in': 'Дата заезда',
            'check_out': 'Дата выезда',
            'guests_count': 'Количество гостей',
            'special_requests': 'Особые пожелания',
        }
        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date', 'class': 'form-input', 'id': 'check-in-date'}),
            'check_out': forms.DateInput(attrs={'type': 'date', 'class': 'form-input', 'id': 'check-out-date'}),
            'guests_count': forms.NumberInput(attrs={'class': 'form-input', 'min': '1'}),
            'special_requests': forms.Textarea(
                attrs={'rows': 3, 'class': 'form-input', 'placeholder': 'Укажите ваши пожелания (необязательно)'}),
        }

    def __init__(self, *args, room=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.room = room
        if room:
            self.fields['guests_count'].widget.attrs['max'] = room.capacity

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')
        guests_count = cleaned_data.get('guests_count')

        if check_in and check_in < date.today():
            raise ValidationError('Дата заезда не может быть в прошлом')

        if check_in and check_out:
            if check_out <= check_in:
                raise ValidationError('Дата выезда должна быть позже даты заезда')

        if self.room and guests_count:
            if guests_count > self.room.capacity:
                raise ValidationError(f'Количество гостей не может превышать {self.room.capacity}')

        return cleaned_data


class ReviewForm(forms.ModelForm):
    """Форма отзыва"""

    class Meta:
        model = Review
        fields = ['rating', 'title', 'comment']
        labels = {
            'rating': 'Оценка',
            'title': 'Заголовок отзыва',
            'comment': 'Ваш отзыв',
        }
        widgets = {
            'rating': forms.Select(choices=[(i, f'{i} звёзд') for i in range(1, 6)], attrs={'class': 'form-input'}),
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Краткий заголовок'}),
            'comment': forms.Textarea(
                attrs={'rows': 5, 'class': 'form-input', 'placeholder': 'Расскажите о вашем опыте'}),
        }