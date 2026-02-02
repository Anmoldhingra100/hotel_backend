from django.db import models
from django.utils import timezone
from django.conf import settings


# ================== HOTEL ==================
class Hotel(models.Model):
    hotel_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
    )

    hotel_name = models.CharField(max_length=255)
    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True
    )
    description = models.TextField()

    price_per_hour = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_full_day = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    location = models.CharField(max_length=255)
    total_rooms = models.PositiveIntegerField()
    contact = models.CharField(max_length=20)
    email = models.EmailField()

    rating = models.DecimalField(max_digits=3, decimal_places=1)  # allow up to 10.0
    total_review = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.hotel_id:
            last_id = Hotel.objects.aggregate(models.Max("id"))["id__max"] or 0
            self.hotel_id = f"HOTEL-{last_id+1:04d}"

        if not self.slug:
            self.slug = self.hotel_id

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.hotel_name} ({self.hotel_id})"


# ================== HOTEL IMAGES ==================
class HotelImage(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        related_name="hotel_images",
        on_delete=models.CASCADE
    )
    image = models.ImageField(upload_to="hotels/images/")
    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.hotel.hotel_name} Image"


# ================== HOTEL FACILITIES ==================
class HotelFacility(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        related_name="facilities",
        on_delete=models.CASCADE
    )
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} - {self.hotel.hotel_name}"


# ================== ROOMS ==================
class Room(models.Model):
    room_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )

    hotel = models.ForeignKey(
        Hotel,
        related_name="rooms",
        on_delete=models.CASCADE
    )

    room_type = models.CharField(max_length=100)
    description = models.TextField(default="na")

    capacity = models.PositiveIntegerField(help_text="Number of guests")
    bed_type = models.CharField(max_length=100, default="Luxury")
    size_sqft = models.PositiveIntegerField(help_text="Room size in square feet", default=1)
    price_per_hour = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    available_rooms = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.room_id:
            last_id = Room.objects.aggregate(models.Max("id"))["id__max"] or 0
            self.room_id = f"ROOM-{last_id+1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.room_type} - {self.hotel.hotel_name} ({self.room_id})"


# ================== ROOM IMAGES ==================
class RoomImage(models.Model):
    room = models.ForeignKey(
        Room,
        related_name="room_images",
        on_delete=models.CASCADE
    )
    image = models.ImageField(upload_to="hotels/rooms/")
    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.room.room_type} Image"


# ================== ROOM AMENITIES ==================
class RoomAmenity(models.Model):
    room = models.ForeignKey(
        Room,
        related_name="amenities",
        on_delete=models.CASCADE
    )
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} - {self.room.room_type}"


# ================== ROOM POLICIES ==================
class RoomPolicy(models.Model):
    room = models.ForeignKey(
        Room,
        related_name="policies",
        on_delete=models.CASCADE
    )
    title = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return f"{self.title} - {self.room.room_type}"



# ================== BOOKING ==================
from django.db import models
from django.conf import settings

class Booking(models.Model):

    STAY_MODE_CHOICES = (
        ("NIGHT", "Night"),
        ("HOURLY", "Hourly"),
    )

    PAYMENT_MODE_CHOICES = (
        ("PAY_AT_HOTEL", "Pay at Hotel"),
        ("ONLINE", "Online"),
    )

    PAYMENT_STATUS_CHOICES = (
        ("PENDING", "Pending"),
        ("PAID", "Paid"),
        ("FAILED", "Failed"),
    )

    BOOKING_STATUS_CHOICES = (
        ("RESERVED", "Reserved"),
        ("CONFIRMED", "Confirmed"),
        ("CANCELLED", "Cancelled"),
    )

    booking_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        default=None,
        null=True,
        blank=True
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
        default=None,
        null=True,
        blank=True
    )

    hotel = models.ForeignKey(
        "Hotel",
        on_delete=models.CASCADE,
        default=None,
        null=True,
        blank=True
    )

    room = models.ForeignKey(
        "Room",
        on_delete=models.CASCADE,
        default=None,
        null=True,
        blank=True
    )

    stay_mode = models.CharField(
        max_length=10,
        choices=STAY_MODE_CHOICES,
        default=None,
        null=True,
        blank=True
    )

    check_in = models.DateField(default=None, null=True, blank=True)
    check_out = models.DateField(default=None, null=True, blank=True)
    check_in_time = models.TimeField(default=None, null=True, blank=True)

    hours = models.PositiveIntegerField(default=None, null=True, blank=True)

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=None,
        null=True,
        blank=True
    )

    payment_mode = models.CharField(
        max_length=20,
        choices=PAYMENT_MODE_CHOICES,
        default=None,
        null=True,
        blank=True
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default=None,
        null=True,
        blank=True
    )

    booking_status = models.CharField(
        max_length=20,
        choices=BOOKING_STATUS_CHOICES,
        default=None,
        null=True,
        blank=True
    )

    # Guest details
    guest_first_name = models.CharField(max_length=100, default=None, null=True, blank=True)
    guest_last_name = models.CharField(max_length=100, default=None, null=True, blank=True)
    guest_email = models.EmailField(default=None, null=True, blank=True)
    guest_phone = models.CharField(max_length=20, default=None, null=True, blank=True)
    guest_country = models.CharField(max_length=50, default=None, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.booking_id:
            last_id = Booking.objects.aggregate(models.Max("id"))["id__max"] or 0
            self.booking_id = f"BK-{last_id+1:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.booking_id or "No Booking ID"