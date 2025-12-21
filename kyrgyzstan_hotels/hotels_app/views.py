from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Min
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    BookingForm,
    LoginForm,
    ProfileEditForm,
    RegisterForm,
    ReviewForm,
)
from .models import Booking, City, Favorite, Hotel, Review, Room


def home(request: HttpRequest) -> HttpResponse:
    featured_cities = City.objects.all()[:6]
    top_hotels = (
        Hotel.objects.select_related("city")
        .all()
        .order_by("-stars", "name")[:8]
    )

    context = {
        "featured_cities": featured_cities,
        "top_hotels": top_hotels,
    }
    return render(request, "hotels_app/home.html", context)


def city_list(request: HttpRequest) -> HttpResponse:
    search_query = request.GET.get("search", "").strip()
    cities = City.objects.all()

    if search_query:
        cities = cities.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    context = {
        "cities": cities,
        "search_query": search_query,
    }
    return render(request, "hotels_app/city_list.html", context)


def city_detail(request: HttpRequest, city_id: int) -> HttpResponse:
    city = get_object_or_404(City, id=city_id)
    hotels = city.hotels.select_related("city").all()
    stars = request.GET.get("stars")
    if stars and stars.isdigit():
        hotels = hotels.filter(stars=int(stars))
    sort_by = request.GET.get("sort", "stars")
    if sort_by == "stars":
        hotels = hotels.order_by("-stars", "name")
    elif sort_by == "name":
        hotels = hotels.order_by("name")

    context = {
        "city": city,
        "hotels": hotels,
    }
    return render(request, "hotels_app/city_detail.html", context)


def hotel_list(request: HttpRequest) -> HttpResponse:

    hotels = (
        Hotel.objects.select_related("city")
        .annotate(price_from=Min("rooms__price_per_night"))
        .all()
    )
    cities = City.objects.all()

    search = request.GET.get("q", "").strip()
    if search:
        hotels = hotels.filter(
            Q(name__icontains=search)
            | Q(city__name__icontains=search)
            | Q(description__icontains=search)
        )

    stars = request.GET.get("stars")
    if stars and stars.isdigit():
        hotels = hotels.filter(stars=int(stars))

    sort = request.GET.get("sort", "-stars")
    allowed_sorts = ["name", "-name", "price_from", "-price_from", "stars", "-stars"]
    if sort in allowed_sorts:
        hotels = hotels.order_by(sort)
    else:
        hotels = hotels.order_by("-stars", "name")

    context = {
        "hotels": hotels,
        "cities": cities,
        "search_query": search,
        "current_stars": stars,
        "current_sort": sort,
        "page_title": "Все отели Кыргызстана",
    }
    return render(request, "hotels_app/hotel_list.html", context)


def hotel_detail(request: HttpRequest, hotel_id: int) -> HttpResponse:
    hotel = get_object_or_404(
        Hotel.objects.select_related("city"), id=hotel_id
    )
    rooms = hotel.rooms.filter(is_available=True)
    reviews = hotel.reviews.select_related("user").all()[:10]

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(
            user=request.user, hotel=hotel
        ).exists()

    context = {
        "hotel": hotel,
        "rooms": rooms,
        "reviews": reviews,
        "is_favorite": is_favorite,
    }
    return render(request, "hotels_app/hotel_detail.html", context)


@login_required
def booking_form(request: HttpRequest, room_id: int) -> HttpResponse:
    room = get_object_or_404(Room.objects.select_related("hotel"), id=room_id)

    if not room.is_available:
        messages.error(
            request, "К сожалению, этот номер недоступен для бронирования."
        )
        return redirect("hotels_app:hotel_detail", hotel_id=room.hotel.id)

    if request.method == "POST":
        form = BookingForm(request.POST, room=room)
        if form.is_valid():
            booking: Booking = form.save(commit=False)
            booking.user = request.user
            booking.room = room

            nights = (booking.check_out - booking.check_in).days
            booking.total_price = room.price_per_night * nights

            booking.save()

            room.is_available = False
            room.save(update_fields=["is_available"])

            return redirect(
                "hotels_app:booking_success", booking_id=booking.id
            )
    else:
        form = BookingForm(room=room)

    context = {
        "form": form,
        "room": room,
        "hotel": room.hotel,
    }
    return render(request, "hotels_app/booking_form.html", context)


@login_required
def booking_success(request: HttpRequest, booking_id: int) -> HttpResponse:
    booking = get_object_or_404(
        Booking.objects.select_related("room", "room__hotel"),
        id=booking_id,
        user=request.user,
    )

    context = {
        "booking": booking,
    }
    return render(request, "hotels_app/booking_success.html", context)


@login_required
def cancel_booking(request: HttpRequest, booking_id: int) -> JsonResponse:
    if request.method != "POST":
        return JsonResponse(
            {"success": False, "message": "Неверный запрос"}, status=400
        )

    booking = get_object_or_404(
        Booking.objects.select_related("room"), id=booking_id, user=request.user
    )

    if not booking.can_cancel():
        return JsonResponse(
            {
                "success": False,
                "message": "Невозможно отменить это бронирование",
            },
            status=400,
        )

    booking.status = "cancelled"
    booking.save(update_fields=["status"])

    room = booking.room
    room.is_available = True
    room.save(update_fields=["is_available"])

    return JsonResponse(
        {"success": True, "message": "Бронирование успешно отменено"}
    )


@login_required
def review_form(request: HttpRequest, hotel_id: int) -> HttpResponse:
    hotel = get_object_or_404(Hotel, id=hotel_id)

    has_booking = Booking.objects.filter(
        user=request.user,
        room__hotel=hotel,
        status="completed",
    ).exists()

    # if not has_booking:
    #     messages.warning(
    #         request,
    #         "Вы можете оставить отзыв только после проживания в отеле.",
    #     )
    #     return redirect("hotels_app:hotel_detail", hotel_id=hotel.id)

    if Review.objects.filter(user=request.user, hotel=hotel).exists():
        messages.info(
            request, "Вы уже оставили отзыв для этого отеля."
        )
        return redirect("hotels_app:hotel_detail", hotel_id=hotel.id)

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review: Review = form.save(commit=False)
            review.user = request.user
            review.hotel = hotel
            review.save()

            messages.success(request, "Спасибо за ваш отзыв!")
            return redirect("hotels_app:hotel_detail", hotel_id=hotel.id)
    else:
        form = ReviewForm()


    context = {
        "form": form,
        "hotel": hotel,
    }
    return render(request, "hotels_app/review_form.html", context)


def register_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("hotels_app:home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно!")
            return redirect("hotels_app:home")
    else:
        form = RegisterForm()

    context = {"form": form}
    return render(request, "hotels_app/register.html", context)


def login_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("hotels_app:home")

    if request.method == "POST":
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}!")
            next_url = request.GET.get("next") or "hotels_app:home"
            return redirect(next_url)
    else:
        form = LoginForm()

    context = {"form": form}
    return render(request, "hotels_app/login.html", context)


def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    messages.info(request, "Вы вышли из системы.")
    return redirect("hotels_app:home")


@login_required
def profile(request: HttpRequest) -> HttpResponse:
    user = request.user

    bookings = ( user.bookings.select_related("room", "room__hotel").all().order_by("-created_at"))
    reviews = (user.reviews.select_related("hotel").all().order_by("-created_at") )
    favorites = user.favorites.select_related("hotel", "hotel__city").all()

    if request.method == "POST":
        form = ProfileEditForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль успешно обновлён!")
            return redirect("hotels_app:profile")
    else:
        form = ProfileEditForm(instance=user)

    context = {
        "form": form,
        "bookings": bookings,
        "reviews": reviews,
        "favorites": favorites,
    }
    return render(request, "hotels_app/profile.html", context)


@login_required
def toggle_favorite(request: HttpRequest, hotel_id: int) -> JsonResponse:
    if request.method != "POST":
        return JsonResponse({"success": False}, status=400)

    hotel = get_object_or_404(Hotel, id=hotel_id)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user, hotel=hotel
    )

    if not created:
        favorite.delete()
        return JsonResponse({"success": True, "action": "removed"})

    return JsonResponse({"success": True, "action": "added"})
