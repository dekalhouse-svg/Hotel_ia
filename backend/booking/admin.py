from django.contrib import admin
from .models import Hotel, RoomType, Inventory, Booking, BookingLine, PaymentRecord, Favorite, Review, Message, Notification

class RoomInline(admin.TabularInline):
    model = RoomType
    extra = 0

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "status", "owner")
    list_filter = ("status", "city")
    search_fields = ("name", "city", "address")
    inlines = [RoomInline]

admin.site.register([Inventory, Booking, BookingLine, PaymentRecord, Favorite, Review, Message, Notification])
