"""
URL configuration for hotelproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from hotelapp.views import HotelDetailAPIView,RegisterAPIView,LoginAPIView,CreateBookingAPIView,LoggedInUserAPIView,RoomDetailAPIView,PayAtHotelBookingAPIView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/hotels/', HotelDetailAPIView.as_view(), name='hotel-list'),
    path('api/hotels/<str:hotel_id>/', HotelDetailAPIView.as_view(), name='hotel-detail'),
    path(
        'api/hotels/<str:hotel_id>/<str:room_id>/',
        RoomDetailAPIView.as_view(),
        name='hotel-room-detail'
    ),
    
    path('api/bookings/pay-at-hotel/',PayAtHotelBookingAPIView.as_view(), name="booking"),
    path('api/register/', RegisterAPIView.as_view(), name='register'),
    path('api/login/', LoginAPIView.as_view(), name='login'),
    path("api/booking/create-order/", CreateBookingAPIView.as_view(), name="create-booking"),
    path("api/auth/me/", LoggedInUserAPIView.as_view(), name="logged-in-user"),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)