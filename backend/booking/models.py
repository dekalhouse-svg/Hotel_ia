from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Hotel(models.Model):
    STATUS = [("pending", "En attente"), ("approved", "Approuvé"), ("suspended", "Suspendu")]
    name = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    contact_phone = models.CharField(max_length=30, blank=True)
    description = models.TextField()
    image_url = models.URLField(blank=True)
    price_from = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    amenities = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="approved")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="hotels")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name

class RoomType(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="rooms")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    capacity = models.PositiveSmallIntegerField(default=2)
    price_per_night = models.PositiveIntegerField()
    total_units = models.PositiveSmallIntegerField(default=1)
    image_url = models.URLField(blank=True)
    def __str__(self):
        return f"{self.hotel.name} — {self.name}"

class Inventory(models.Model):
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name="inventory")
    date = models.DateField()
    available_units = models.PositiveSmallIntegerField()
    class Meta:
        unique_together = ("room_type", "date")
        indexes = [models.Index(fields=["room_type", "date"])]

class Booking(models.Model):
    STATUS = [("pending", "En attente"), ("confirmed", "Confirmée"), ("cancelled", "Annulée"), ("completed", "Terminée")]
    PAYMENT = [("unpaid", "Non payé"), ("partial", "Partiel"), ("paid", "Payé")]
    reference = models.CharField(max_length=20, unique=True)
    request_key = models.CharField(max_length=80, unique=True, null=True, blank=True)
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings")
    hotel = models.ForeignKey(Hotel, on_delete=models.PROTECT, related_name="bookings")
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.PositiveSmallIntegerField(default=1)
    status = models.CharField(max_length=12, choices=STATUS, default="confirmed")
    payment_status = models.CharField(max_length=10, choices=PAYMENT, default="unpaid")
    total_amount = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]

class HotelRoom(models.Model):
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name="physical_rooms")
    number = models.CharField(max_length=30)
    is_active = models.BooleanField(default=True)
    class Meta:
        unique_together = ("room_type", "number")
        ordering = ["number"]
    def __str__(self):
        return f"{self.room_type.hotel.name} — {self.room_type.name} — {self.number}"

class BookingLine(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="lines")
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT)
    quantity = models.PositiveSmallIntegerField(default=1)
    unit_price = models.PositiveIntegerField()
    nights = models.PositiveSmallIntegerField()
    room_number = models.CharField(max_length=30, blank=True)
    room_unit = models.ForeignKey(HotelRoom, on_delete=models.SET_NULL, null=True, blank=True, related_name="booking_lines")

class PaymentRecord(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="payments")
    amount = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    note = models.CharField(max_length=240, blank=True)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE)
    class Meta:
        unique_together = ("user", "hotel")

class Review(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Message(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages")
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_messages")
    body = models.TextField()
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=140)
    body = models.CharField(max_length=300)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class AssistantMemory(models.Model):
    """Long-term, user-owned memory for HotelConnect AI."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assistant_memory")
    summary = models.TextField(blank=True, default="")
    recent_messages = models.JSONField(default=list, blank=True)
    total_messages = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Assistant memory — {self.user_id}"
