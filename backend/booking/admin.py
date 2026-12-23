from django.contrib import admin
from .models import Hotel, RoomType, Inventory, HotelRoom, Booking, BookingLine, PaymentRecord, Favorite, Review, Message, Notification

class BookingLineInline(admin.TabularInline):
    model = BookingLine
    extra = 0
    fields = ("room_type", "quantity", "unit_price", "nights", "room_number")

class BookingAdmin(admin.ModelAdmin):
    list_display = ("reference", "guest", "hotel", "check_in", "check_out", "status")
    search_fields = ("reference", "guest__username", "hotel__name")
    list_filter = ("status", "payment_status")
    inlines = [BookingLineInline]

class PhysicalRoomInline(admin.TabularInline):
    model = HotelRoom
    extra = 1

@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "hotel", "capacity", "price_per_night", "total_units")
    list_filter = ("hotel",)
    inlines = [PhysicalRoomInline]

class RoomInline(admin.TabularInline):
    model = RoomType
    extra = 0

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "status", "owner")
    list_filter = ("status", "city")
    search_fields = ("name", "city", "address")
    inlines = [RoomInline]

admin.site.register(Booking, BookingAdmin)
admin.site.register([Inventory, HotelRoom, PaymentRecord, Favorite, Review, Message, Notification])


admin.site.site_header = "HotelConnect AI · Administration"
admin.site.site_title = "HotelConnect AI"
admin.site.index_title = "Espace de pilotage"
