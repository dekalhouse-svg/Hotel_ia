from rest_framework import serializers
from .models import Hotel, RoomType, Booking, BookingLine, Review, PaymentRecord

class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = ["id", "name", "description", "capacity", "price_per_night", "total_units", "image_url"]

class HotelSerializer(serializers.ModelSerializer):
    rooms = RoomSerializer(many=True, read_only=True)
    class Meta:
        model = Hotel
        fields = ["id", "name", "slug", "city", "address", "description", "image_url", "price_from", "rating", "latitude", "longitude", "amenities", "rooms"]

class BookingLineSerializer(serializers.ModelSerializer):
    room_name = serializers.CharField(source="room_type.name", read_only=True)
    class Meta:
        model = BookingLine
        fields = ["id", "room_type", "room_name", "room_number", "quantity", "unit_price", "nights"]

class BookingSerializer(serializers.ModelSerializer):
    hotel_name = serializers.CharField(source="hotel.name", read_only=True)
    hotel_address = serializers.CharField(source="hotel.address", read_only=True)
    hotel_contact_email = serializers.EmailField(source="hotel.owner.email", read_only=True, allow_null=True)
    hotel_contact_phone = serializers.CharField(source="hotel.contact_phone", read_only=True)
    lines = BookingLineSerializer(many=True, read_only=True)
    class Meta:
        model = Booking
        fields = ["id", "reference", "hotel", "hotel_name", "hotel_address", "hotel_contact_email", "hotel_contact_phone", "check_in", "check_out", "guests", "status", "payment_status", "total_amount", "created_at", "lines"]

class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="user.username", read_only=True)
    class Meta:
        model = Review
        fields = ["id", "author", "rating", "comment", "created_at"]

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentRecord
        fields = ["id", "amount", "note", "created_at"]
