import nested_admin
from django.contrib import admin
from .models import (
    Hotel, HotelImage, HotelFacility,
    Room, RoomImage, RoomAmenity, RoomPolicy,
    Booking
)

# ================== ROOM IMAGE INLINE ==================
class RoomImageInline(nested_admin.NestedStackedInline):
    model = RoomImage
    extra = 1
    can_delete = True


# ================== ROOM INLINE ==================
class RoomInline(nested_admin.NestedStackedInline):
    model = Room
    extra = 1
    inlines = [RoomImageInline]  # Nested room images
    show_change_link = False
    can_delete = True


# ================== HOTEL IMAGE INLINE ==================
class HotelImageInline(nested_admin.NestedStackedInline):
    model = HotelImage
    extra = 1
    can_delete = True


# ================== HOTEL FACILITY INLINE ==================
class HotelFacilityInline(nested_admin.NestedStackedInline):
    model = HotelFacility
    extra = 1
    can_delete = True


# ================== HOTEL ADMIN ==================
@admin.register(Hotel)
class HotelAdmin(nested_admin.NestedModelAdmin):
    list_display = (
        "hotel_id", "hotel_name", "slug",
        "location", "total_rooms", "rating", "total_review"
    )
    search_fields = ("hotel_name", "hotel_id", "location")
    list_filter = ("rating", "location")
    readonly_fields = ("hotel_id", "created_at", "updated_at")
    inlines = [
        HotelImageInline,
        HotelFacilityInline,
        RoomInline,
    ]


# ================== ROOM AMENITY INLINE ==================
class RoomAmenityInline(admin.TabularInline):
    model = RoomAmenity
    extra = 1


# ================== ROOM POLICY INLINE ==================
class RoomPolicyInline(admin.TabularInline):
    model = RoomPolicy
    extra = 1


# ================== ROOM ADMIN ==================
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = (
        "room_id", "room_type", "hotel",
        "capacity", "available_rooms", "price_per_night"
    )
    search_fields = ("room_id", "room_type", "hotel__hotel_name")
    list_filter = ("hotel", "capacity")
    readonly_fields = ("room_id", "created_at", "updated_at")
    inlines = [RoomAmenityInline, RoomPolicyInline]


# ================== ROOM IMAGE ADMIN ==================
@admin.register(RoomImage)
class RoomImageAdmin(admin.ModelAdmin):
    list_display = ("room", "image", "is_primary")


# ================== BOOKING ADMIN ==================
from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "booking_id",
        "user",
        "hotel",
        "room",
        "stay_mode",
        "check_in",
        "check_out",
        "hours",
        "total_amount",
        "payment_mode",
        "payment_status",
        "booking_status",
        "guest_first_name",
        "guest_last_name",
        "guest_email",
        "guest_phone",
        "created_at",
    )
    list_filter = (
        "stay_mode",
        "payment_mode",
        "payment_status",
        "booking_status",
        "hotel",
        "room",
        "created_at",
    )
    search_fields = (
        "booking_id",
        "user__username",
        "hotel__name",
        "room__room_number",
        "guest_first_name",
        "guest_last_name",
        "guest_email",
        "guest_phone",
    )
    ordering = ("-created_at",)
    readonly_fields = ("booking_id", "created_at")

# ================== ADMIN SITE CUSTOMIZATION ==================
admin.site.site_header = "StarX Hotel Administration"
admin.site.site_title = "StarX Hotel Admin Portal"
admin.site.index_title = "Welcome to StarX Hotel Administration Dashboard"
