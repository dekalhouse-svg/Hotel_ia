from datetime import timedelta
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework import status
from .models import Hotel, RoomType, Booking, PaymentRecord, Inventory

class AdminOverview(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        today = timezone.localdate()
        return Response({
            "hotels": Hotel.objects.count(),
            "approved_hotels": Hotel.objects.filter(status="approved").count(),
            "pending_hotels": Hotel.objects.filter(status="pending").count(),
            "bookings": Booking.objects.count(),
            "today_bookings": Booking.objects.filter(created_at__date=today).count(),
            "users": get_user_model().objects.count(),
            "revenue": PaymentRecord.objects.aggregate(total=Sum("amount"))["total"] or 0,
            "recent_bookings": list(Booking.objects.select_related("guest", "hotel").order_by("-created_at").values(
                "id", "reference", "guest__username", "hotel__name", "check_in", "check_out", "status", "payment_status", "total_amount", "created_at"
            )[:8]),
        })

class AdminHotels(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        rows = Hotel.objects.select_related("owner").order_by("-created_at")
        return Response([{
            "id": h.id, "name": h.name, "city": h.city, "address": h.address,
            "status": h.status, "owner": h.owner.username if h.owner else "—",
            "rooms": h.rooms.count(), "price_from": h.price_from,
            "created_at": h.created_at,
        } for h in rows])
    def patch(self, request):
        hotel = Hotel.objects.filter(pk=request.data.get("id")).first()
        if not hotel:
            return Response({"detail": "Hôtel introuvable."}, status=404)
        new_status = request.data.get("status")
        if new_status not in {"pending", "approved", "suspended"}:
            return Response({"detail": "Statut invalide."}, status=400)
        hotel.status = new_status
        hotel.save(update_fields=["status"])
        return Response({"id": hotel.id, "status": hotel.status})

class AdminBookings(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        rows = Booking.objects.select_related("guest", "hotel").prefetch_related("lines").order_by("-created_at")
        return Response([{
            "id": b.id, "reference": b.reference, "client": b.guest.username,
            "hotel": b.hotel.name, "city": b.hotel.city, "check_in": b.check_in,
            "check_out": b.check_out, "guests": b.guests, "status": b.status,
            "payment_status": b.payment_status, "total_amount": b.total_amount,
            "rooms": ", ".join(f"{line.room_type.name} × {line.quantity}" for line in b.lines.all()),
            "created_at": b.created_at,
        } for b in rows])
    @transaction.atomic
    def patch(self, request):
        booking = Booking.objects.select_for_update().filter(pk=request.data.get("id")).first()
        if not booking:
            return Response({"detail": "Réservation introuvable."}, status=404)
        value = request.data.get("status")
        if value not in {"pending", "confirmed", "cancelled", "completed"}:
            return Response({"detail": "Statut invalide."}, status=400)
        if booking.status == "cancelled" and value != "cancelled":
            return Response({"detail": "Une réservation annulée ne peut pas être réactivée."}, status=400)
        if booking.status == "completed" and value != "completed":
            return Response({"detail": "Une réservation terminée ne peut plus être modifiée."}, status=400)
        if value == "cancelled" and booking.status != "cancelled":
            for line in booking.lines.select_related("room_type"):
                for offset in range((booking.check_out - booking.check_in).days):
                    day = booking.check_in + timedelta(days=offset)
                    inventory, _ = Inventory.objects.select_for_update().get_or_create(
                        room_type=line.room_type, date=day,
                        defaults={"available_units": line.room_type.total_units}
                    )
                    inventory.available_units = min(line.room_type.total_units, inventory.available_units + line.quantity)
                    inventory.save(update_fields=["available_units"])
        booking.status = value
        booking.save(update_fields=["status"])
        return Response({"id": booking.id, "status": booking.status})

class AdminUsers(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        User = get_user_model()
        return Response([{
            "id": u.id, "username": u.username, "first_name": u.first_name,
            "last_name": u.last_name, "email": u.email, "is_staff": u.is_staff,
            "is_active": u.is_active, "date_joined": u.date_joined,
            "bookings": u.bookings.count() if hasattr(u, "bookings") else 0,
        } for u in User.objects.order_by("-date_joined")])

class AdminRooms(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        return Response([{
            "id": r.id, "hotel": r.hotel.name, "city": r.hotel.city,
            "name": r.name, "capacity": r.capacity, "price": r.price_per_night,
            "units": r.total_units, "physical_units": r.physical_rooms.filter(is_active=True).count(),
        } for r in RoomType.objects.select_related("hotel").order_by("hotel__name", "name")])
