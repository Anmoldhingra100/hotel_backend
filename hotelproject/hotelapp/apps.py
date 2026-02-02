from django.apps import AppConfig

class HotelConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'hotelapp'  # ✅ Update this to match your actual app folder name

    def ready(self):
        # ✅ This ensures your signals are registered when the app loads
        import hotelapp.signals
