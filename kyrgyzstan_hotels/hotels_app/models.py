from django.db import models
from django.contrib.auth.models import AbstractUser
from phonenumber_field.modelfields import PhoneNumberField
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class UserProfile(AbstractUser):
    """Кастомный пользователь"""
    phone = PhoneNumberField(verbose_name='Телефон', blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', verbose_name='Аватар', blank=True, null=True)
    birth_date = models.DateField(verbose_name='Дата рождения', blank=True, null=True)
    bio = models.TextField(verbose_name='О себе', blank=True)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.username


class Country(models.Model):
    """Страна"""
    name = models.CharField(max_length=100, verbose_name='Название', unique=True)
    code = models.CharField(max_length=3, verbose_name='Код', unique=True)
    description = models.TextField(verbose_name='Описание', blank=True)

    class Meta:
        verbose_name = 'Страна'
        verbose_name_plural = 'Страны'
        ordering = ['name']

    def __str__(self):
        return self.name


class City(models.Model):
    """Город"""
    name = models.CharField(max_length=100, verbose_name='Название')
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='cities', verbose_name='Страна')
    description = models.TextField(verbose_name='Описание')
    image = models.ImageField(upload_to='cities/', verbose_name='Фото города')
    population = models.IntegerField(verbose_name='Население', blank=True, null=True)

    class Meta:
        verbose_name = 'Город'
        verbose_name_plural = 'Города'
        ordering = ['name']
        unique_together = ['name', 'country']

    def __str__(self):
        return f"{self.name}, {self.country.name}"

    def hotels_count(self):
        return self.hotels.count()


class Hotel(models.Model):
    """Отель"""
    STAR_CHOICES = [(i, f'{i} звёзд{"а" if i in [1] else "ы" if i in [2, 3, 4] else ""}') for i in range(1, 6)]

    name = models.CharField(max_length=200, verbose_name='Название')
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='hotels', verbose_name='Город')
    address = models.CharField(max_length=300, verbose_name='Адрес')
    description = models.TextField(verbose_name='Описание')
    stars = models.IntegerField(choices=STAR_CHOICES, verbose_name='Звёзды', default=3)
    image = models.ImageField(upload_to='hotels/', verbose_name='Главное фото')
    phone = PhoneNumberField(verbose_name='Телефон')
    email = models.EmailField(verbose_name='Email')
    check_in_time = models.TimeField(verbose_name='Время заезда', default='14:00')
    check_out_time = models.TimeField(verbose_name='Время выезда', default='12:00')
    amenities = models.TextField(verbose_name='Удобства (через запятую)', help_text='WiFi, Бассейн, Парковка и т.д.')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Отель'
        verbose_name_plural = 'Отели'
        ordering = ['-stars', 'name']

    def __str__(self):
        return f"{self.name} ({self.stars}★)"

    def get_amenities_list(self):
        return [a.strip() for a in self.amenities.split(',') if a.strip()]

    def average_rating(self):
        reviews = self.reviews.all()
        if reviews:
            return round(sum(r.rating for r in reviews) / len(reviews), 1)
        return 0

    def reviews_count(self):
        return self.reviews.count()


class Room(models.Model):
    """Номер"""
    ROOM_TYPES = [
        ('single', 'Одноместный'),
        ('double', 'Двухместный'),
        ('twin', 'Twin'),
        ('suite', 'Люкс'),
        ('family', 'Семейный'),
    ]

    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='rooms', verbose_name='Отель')
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES, verbose_name='Тип номера')
    room_number = models.CharField(max_length=10, verbose_name='Номер комнаты')
    capacity = models.IntegerField(verbose_name='Вместимость', validators=[MinValueValidator(1)])
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена за ночь')
    description = models.TextField(verbose_name='Описание номера')
    image = models.ImageField(upload_to='rooms/', verbose_name='Фото номера')
    is_available = models.BooleanField(default=True, verbose_name='Доступен')
    area = models.IntegerField(verbose_name='Площадь (м²)', blank=True, null=True)

    class Meta:
        verbose_name = 'Номер'
        verbose_name_plural = 'Номера'
        ordering = ['hotel', 'room_number']
        unique_together = ['hotel', 'room_number']

    def __str__(self):
        return f"{self.hotel.name} - {self.room_number} ({self.get_room_type_display()})"


class Booking(models.Model):
    """Бронирование"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]

    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='bookings',
                             verbose_name='Пользователь')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings', verbose_name='Номер')
    check_in = models.DateField(verbose_name='Дата заезда')
    check_out = models.DateField(verbose_name='Дата выезда')
    guests_count = models.IntegerField(verbose_name='Количество гостей', validators=[MinValueValidator(1)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Общая стоимость')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed', verbose_name='Статус')
    special_requests = models.TextField(verbose_name='Особые пожелания', blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата бронирования')

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-created_at']

    def __str__(self):
        return f"Бронь #{self.id} - {self.user.username} - {self.room}"

    def nights_count(self):
        return (self.check_out - self.check_in).days

    def can_cancel(self):
        """Можно отменить, если дата заезда в будущем и статус не отменён"""
        return self.check_in > timezone.now().date() and self.status != 'cancelled'


class Review(models.Model):
    """Отзыв"""
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='reviews', verbose_name='Пользователь')
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='reviews', verbose_name='Отель')
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name='review',
                                verbose_name='Бронирование')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name='Оценка')
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    comment = models.TextField(verbose_name='Комментарий')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отзыва')

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.hotel.name} ({self.rating}★)"


class Favorite(models.Model):
    """Избранное"""
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='favorites',
                             verbose_name='Пользователь')
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='favorited_by', verbose_name='Отель')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Добавлено')

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        unique_together = ['user', 'hotel']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} → {self.hotel.name}"