from django.urls import path
from . import views

app_name = 'hotels_app'

urlpatterns = [
    # Главная
    path('', views.home, name='home'),
    path('cities/', views.city_list, name='city_list'),
    path('city/<int:city_id>/', views.city_detail, name='city_detail'),
    path('hotels/', views.hotel_list, name='hotel_list'),
    path('hotel/<int:hotel_id>/', views.hotel_detail, name='hotel_detail'),
    path('booking/<int:room_id>/', views.booking_form, name='booking_form'),
    path('booking/success/<int:booking_id>/', views.booking_success, name='booking_success'),
    path('booking/cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('review/<int:hotel_id>/', views.review_form, name='review_form'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    ]