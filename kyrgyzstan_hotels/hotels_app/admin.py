from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import UserProfile, Country, City, Hotel, Room, Booking, Review


@admin.register(UserProfile)
class UserProfileAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'phone', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {'fields': ('phone', 'avatar', 'birth_date', 'bio')}),
    )


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'population']
    list_filter = ['country']
    search_fields = ['name']


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'stars', 'phone', 'email']
    list_filter = ['stars', 'city']
    search_fields = ['name', 'address']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['hotel', 'room_number', 'room_type', 'capacity', 'price_per_night', 'is_available']
    list_filter = ['hotel', 'room_type', 'is_available']
    search_fields = ['room_number', 'hotel__name']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'room', 'check_in', 'check_out', 'status', 'total_price', 'created_at']
    list_filter = ['status', 'check_in', 'check_out']
    search_fields = ['user__username', 'room__hotel__name']
    date_hierarchy = 'created_at'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'hotel', 'rating', 'title', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'hotel__name', 'title']


