from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    HotelDetailSerializer,
    BookingCreateSerializer,
    RoomSerializer,
)
from .models import Hotel, Booking, Room
from .utils import StandardResponseMixin

User = get_user_model()


# ================= REGISTER API =================
class RegisterAPIView(StandardResponseMixin, APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            return self.success_response(
                data={
                    "name": user.first_name,
                    "email": user.email,
                },
                message="User registered successfully",
                status_code=status.HTTP_201_CREATED,
            )

        return self.error_response(
            message="Registration failed",
            data=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST,
        )


# ================= LOGIN API =================
class LoginAPIView(StandardResponseMixin, APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        refresh = RefreshToken.for_user(user)

        return self.success_response(
            data={
                "user": {
                    "name": user.first_name,
                    "email": user.email,
                },
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            message="Login successful",
        )


# ================= HOTEL LIST & DETAIL API =================
class HotelDetailAPIView(StandardResponseMixin, APIView):
    """
    GET:
    - All ACTIVE hotels (if hotel_id not provided)
    - Single ACTIVE hotel (if hotel_id provided)
    """

    def get(self, request, hotel_id=None):

        # ✅ LIST ACTIVE HOTELS
        if hotel_id is None:
            hotels = Hotel.objects.filter(is_active=True)
            serializer = HotelDetailSerializer(
                hotels,
                many=True,
                context={"request": request},
            )
            return self.success_response(
                data=serializer.data,
                count=hotels.count(),
            )

        # ✅ HOTEL DETAIL (ONLY IF ACTIVE)
        try:
            hotel = Hotel.objects.get(
                hotel_id=hotel_id,
                is_active=True,
            )
        except Hotel.DoesNotExist:
            return self.error_response(
                message="Hotel not found or inactive",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        serializer = HotelDetailSerializer(
            hotel,
            context={"request": request},
        )
        return self.success_response(data=serializer.data)


# ================= ROOM DETAIL API =================
class RoomDetailAPIView(StandardResponseMixin, APIView):
    """
    GET:
    - Single room details (only if hotel is ACTIVE)
    """

    def get(self, request, hotel_id, room_id):

        # ✅ HOTEL MUST BE ACTIVE
        try:
            hotel = Hotel.objects.get(
                hotel_id=hotel_id,
                is_active=True,
            )
        except Hotel.DoesNotExist:
            return self.error_response(
                message="Hotel not found or inactive",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        try:
            room = Room.objects.get(
                room_id=room_id,
                hotel=hotel,
            )
        except Room.DoesNotExist:
            return self.error_response(
                message="Room not found for this hotel",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        serializer = RoomSerializer(
            room,
            context={"request": request},
        )

        return self.success_response(
            data=serializer.data,
            message="Room details fetched successfully",
        )


# ================= CREATE BOOKING API =================
class CreateBookingAPIView(StandardResponseMixin, APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BookingCreateSerializer(
            data=request.data,
            context={"request": request},
        )

        if serializer.is_valid():
            hotel = serializer.validated_data.get("hotel")

            # ✅ BLOCK INACTIVE HOTEL
            if hotel and not hotel.is_active:
                return self.error_response(
                    message="This hotel is currently unavailable",
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

            booking = serializer.save()

            return self.success_response(
                data={
                    "booking_id": booking.booking_id,
                    "total_amount": booking.total_amount,
                    "booking_type": booking.booking_type,
                },
                message="Booking created successfully",
                status_code=status.HTTP_201_CREATED,
            )

        return self.error_response(
            message="Booking failed",
            data=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST,
        )


# ================= PAY AT HOTEL BOOKING API =================
class PayAtHotelBookingAPIView(StandardResponseMixin, APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BookingCreateSerializer(
            data=request.data,
            context={"request": request},
        )

        if serializer.is_valid():
            hotel = serializer.validated_data.get("hotel")

            # ✅ BLOCK INACTIVE HOTEL
            if hotel and not hotel.is_active:
                return self.error_response(
                    message="This hotel is currently unavailable",
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

            booking = serializer.save()

            return self.success_response(
                message="Booking reserved",
                data={
                    "booking_id": booking.booking_id,
                    "hotel_name": booking.hotel.hotel_name,
                    "room_type": booking.room.room_type,
                    "payment_mode": booking.payment_mode,
                    "payment_status": booking.payment_status,
                    "check_in": booking.check_in,
                    "check_out": booking.check_out,
                    "total_amount": booking.total_amount,
                },
                status_code=status.HTTP_201_CREATED,
            )

        return self.error_response(
            message="Booking failed",
            data=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST,
        )


# ================= LOGGED-IN USER DETAILS =================
class LoggedInUserAPIView(StandardResponseMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        return self.success_response(
            data={
                "name": user.first_name or user.username,
                "email": user.email,
            },
            message="Logged in user details",
        )
