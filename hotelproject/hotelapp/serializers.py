from django.contrib.auth import get_user_model, authenticate
from rest_framework import serializers

from .models import Hotel, HotelImage, HotelFacility, Room, RoomImage, RoomAmenity, RoomPolicy, Booking

User = get_user_model()


# ================= REGISTER SERIALIZER =================
class RegisterSerializer(serializers.ModelSerializer):
    name = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("name", "email", "password")
        extra_kwargs = {
            "password": {"write_only": True}
        }

    def validate(self, attrs):
        email = attrs.get("email")
        if User.objects.filter(username=email).exists():
            raise serializers.ValidationError(
                {"email": "User with this email already exists"}
            )
        return attrs

    def create(self, validated_data):
        name = validated_data.pop("name")
        email = validated_data["email"]
        password = validated_data["password"]

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name
        )
        return user


# ================= LOGIN SERIALIZER =================
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            raise serializers.ValidationError("Both email and password are required")

        user = authenticate(username=email, password=password)
        if user is None:
            raise serializers.ValidationError("Invalid email or password")
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")

        data["user"] = user
        return data


# ================= ROOM RELATED SERIALIZERS =================
class RoomImageSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(use_url=True)

    class Meta:
        model = RoomImage
        fields = ("image",)


class RoomAmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomAmenity
        fields = ("name",)


class RoomPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomPolicy
        fields = ("title", "description")


class RoomSerializer(serializers.ModelSerializer):
    room_images = RoomImageSerializer(many=True, read_only=True)
    amenities = serializers.SerializerMethodField()
    policies = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = (
            "room_id",          # custom identifier
            "room_type",
            "description",
            "capacity",
            "bed_type",
            "size_sqft",
            "available_rooms",
            "price_per_night",
            "price_per_hour",
            "discount_price",
            "room_images",
            "amenities",
            "policies",
        )

    def get_amenities(self, obj):
        return [amenity.name for amenity in obj.amenities.all()]

    def get_policies(self, obj):
        policies = {}
        for policy in obj.policies.all():
            title = policy.title.strip().lower()
            desc = policy.description.strip().lower()
            if title == "refundable":
                policies["refundable"] = desc in ["true", "yes", "1"]
            elif title == "pay_at_hotel":
                policies["pay_at_hotel"] = desc in ["true", "yes", "1"]
            else:
                policies[policy.title] = policy.description
        return policies


# ================= HOTEL RELATED SERIALIZERS =================
class HotelImageSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(use_url=True)

    class Meta:
        model = HotelImage
        fields = ("image",)


class HotelFacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelFacility
        fields = ("name",)


class HotelDetailSerializer(serializers.ModelSerializer):
    facilities = HotelFacilitySerializer(many=True, read_only=True)
    hotel_images = HotelImageSerializer(many=True, read_only=True)
    rooms = RoomSerializer(many=True, read_only=True)
    policies = serializers.SerializerMethodField()

    class Meta:
        model = Hotel
        fields = (
            "hotel_id",         # custom identifier
            "hotel_name",
            "slug",
            "location",
            "description",
            "rating",
            "total_review",
            "price_per_hour",
            "price_full_day",
            "facilities",
            "hotel_images",
            "rooms",
            "policies",
        )

    def get_policies(self, obj):
        return {
            "check_in": "12:00 PM",
            "check_out": "11:00 AM",
            "cancellation": "Free cancellation before 24 hours",
        }


# ================= BOOKING SERIALIZERS =================
class PricingSerializer(serializers.Serializer):
    price_per_night = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    price_per_hour = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)


class BookingCreateSerializer(serializers.Serializer):
    hotel_id = serializers.CharField()
    room_id = serializers.CharField()

    stay_mode = serializers.ChoiceField(choices=["NIGHT", "HOURLY"])
    check_in = serializers.DateField(required=False)
    check_out = serializers.DateField(required=False)
    check_in_time = serializers.TimeField(required=False)
    hours = serializers.IntegerField(required=False)

    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)

    # ✅ NEW FIELD
    payment_mode = serializers.ChoiceField(
        choices=["PAY_AT_HOTEL", "ONLINE"]
    )

    guest = serializers.DictField()

    def validate(self, data):
        try:
            hotel = Hotel.objects.get(hotel_id=data["hotel_id"])
            room = Room.objects.get(room_id=data["room_id"], hotel=hotel)
        except Room.DoesNotExist:
            raise serializers.ValidationError("Invalid hotel or room")

        if data["stay_mode"] == "NIGHT":
            if not data.get("check_in") or not data.get("check_out"):
                raise serializers.ValidationError(
                    "check_in and check_out are required for NIGHT stay"
                )

        if data["stay_mode"] == "HOURLY" and not data.get("hours"):
            raise serializers.ValidationError(
                "hours is required for HOURLY stay"
            )

        guest = data.get("guest", {})
        for field in ["first_name", "last_name", "email", "phone", "country"]:
            if not guest.get(field):
                raise serializers.ValidationError(f"guest.{field} is required")

        data["hotel"] = hotel
        data["room"] = room
        return data

    def create(self, validated_data):
        request = self.context["request"]
        guest = validated_data["guest"]

        payment_mode = validated_data["payment_mode"]

        booking = Booking.objects.create(
            user=request.user if request.user.is_authenticated else None,

            hotel=validated_data["hotel"],
            room=validated_data["room"],

            stay_mode=validated_data["stay_mode"],
            check_in=validated_data.get("check_in"),
            check_out=validated_data.get("check_out"),
            check_in_time=validated_data.get("check_in_time"),
            hours=validated_data.get("hours"),

            total_amount=validated_data["total_amount"],

            # ✅ DYNAMIC PAYMENT MODE
            payment_mode=payment_mode,
            payment_status="PENDING",
            booking_status="RESERVED",

            guest_first_name=guest["first_name"],
            guest_last_name=guest["last_name"],
            guest_email=guest["email"],
            guest_phone=guest["phone"],
            guest_country=guest["country"],
        )

        return booking

