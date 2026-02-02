from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Booking, Room


# When a booking is created → decrease available rooms
@receiver(post_save, sender=Booking)
def decrease_available_rooms(sender, instance, created, **kwargs):
    if created and instance.room:
        room = instance.room
        if room.available_rooms > 0:
            room.available_rooms -= 1
            room.save()


# When a booking is deleted → increase available rooms
@receiver(post_delete, sender=Booking)
def increase_available_rooms(sender, instance, **kwargs):
    if instance.room:
        room = instance.room
        room.available_rooms += 1
        room.save()
