from datetime import timedelta
from decimal import Decimal, InvalidOperation
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from django.utils.text import slugify
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from .views import EmailBasicAuthentication
from .models import Hotel, RoomType, HotelRoom, Booking, PaymentRecord, Inventory

class AdminAPIView(APIView):
    authentication_classes = [EmailBasicAuthentication]

class AdminOverview(AdminAPIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        today = timezone.localdate()
        return Response({
            "hotels": Hotel.objects.count(), "approved_hotels": Hotel.objects.filter(status="approved").count(),
            "pending_hotels": Hotel.objects.filter(status="pending").count(), "bookings": Booking.objects.count(),
            "today_bookings": Booking.objects.filter(created_at__date=today).count(),
            "users": get_user_model().objects.count(),
            "revenue": PaymentRecord.objects.aggregate(total=Sum("amount"))["total"] or 0,
            "recent_bookings": list(Booking.objects.select_related("guest", "hotel").order_by("-created_at").values(
                "id", "reference", "guest__username", "hotel__name", "check_in", "check_out", "status", "payment_status", "total_amount", "created_at")[:8]),
        })

class AdminHotels(AdminAPIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        rows = Hotel.objects.select_related("owner").order_by("-created_at")
        return Response([{"id": h.id, "name": h.name, "slug": h.slug, "city": h.city, "address": h.address,
            "description": h.description, "image_url": h.image_url, "contact_phone": h.contact_phone,
            "status": h.status, "owner": h.owner.username if h.owner else "—", "rooms": h.rooms.count(),
            "price_from": h.price_from, "latitude": h.latitude, "longitude": h.longitude,
            "amenities": h.amenities, "created_at": h.created_at} for h in rows])
    def _save(self, request, hotel=None):
        data = request.data
        created = hotel is None
        required = ["name", "city", "address", "description"]
        if any(not str(data.get(k, getattr(hotel, k, "") if hotel else "")).strip() for k in required):
            return Response({"detail": "Nom, ville, adresse et description sont obligatoires."}, status=400)
        name = str(data.get("name", hotel.name if hotel else "")).strip()
        slug = slugify(str(data.get("slug") or name))[:50] or "hotel"
        base, suffix = slug, 2
        while Hotel.objects.filter(slug=slug).exclude(pk=hotel.pk if hotel else None).exists():
            slug = f"{base}-{suffix}"; suffix += 1
        fields = {
            "name": name, "slug": slug,
            "city": str(data.get("city", hotel.city if hotel else "")).strip(),
            "address": str(data.get("address", hotel.address if hotel else "")).strip(),
            "description": str(data.get("description", hotel.description if hotel else "")).strip(),
            "image_url": str(data.get("image_url", hotel.image_url if hotel else "")).strip(),
            "contact_phone": str(data.get("contact_phone", hotel.contact_phone if hotel else "")).strip(),
        }
        try:
            for coordinate, minimum, maximum in (("latitude", Decimal("-90"), Decimal("90")), ("longitude", Decimal("-180"), Decimal("180"))):
                raw_value = data.get(coordinate, getattr(hotel, coordinate, None) if hotel else None)
                value = None if raw_value is None or str(raw_value).strip() == "" else Decimal(str(raw_value))
                if value is not None and not minimum <= value <= maximum:
                    raise ValueError()
                fields[coordinate] = value
        except (InvalidOperation, TypeError, ValueError):
            return Response({"detail": "Coordonnées géographiques invalides."}, status=400)
        try: fields["price_from"] = max(0, int(data.get("price_from", hotel.price_from if hotel else 0)))
        except (TypeError, ValueError): return Response({"detail": "Tarif invalide."}, status=400)
        fields["amenities"] = data.get("amenities", hotel.amenities if hotel else [])
        if not isinstance(fields["amenities"], list): return Response({"detail": "Équipements invalides."}, status=400)
        if hotel:
            for key, value in fields.items(): setattr(hotel, key, value)
            hotel.save()
        else:
            fields["status"] = data.get("status", "approved")
            if fields["status"] not in {"pending", "approved", "suspended"}: return Response({"detail": "Statut invalide."}, status=400)
            hotel = Hotel.objects.create(**fields)
        return Response({"id": hotel.id, "name": hotel.name, "slug": hotel.slug}, status=201 if created else 200)
    def post(self, request): return self._save(request)
    def patch(self, request):
        hotel = Hotel.objects.filter(pk=request.data.get("id")).first()
        if not hotel: return Response({"detail": "Hôtel introuvable."}, status=404)
        if "status" in request.data and len(request.data) <= 2:
            value = request.data.get("status")
            if value not in {"pending", "approved", "suspended"}: return Response({"detail": "Statut invalide."}, status=400)
            hotel.status = value; hotel.save(update_fields=["status"])
            return Response({"id": hotel.id, "status": hotel.status})
        return self._save(request, hotel)

class AdminBookings(AdminAPIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        rows = Booking.objects.select_related("guest", "hotel").prefetch_related("lines").order_by("-created_at")
        return Response([{"id": b.id, "reference": b.reference, "client": b.guest.username, "hotel": b.hotel.name,
            "city": b.hotel.city, "check_in": b.check_in, "check_out": b.check_out, "guests": b.guests,
            "status": b.status, "payment_status": b.payment_status, "total_amount": b.total_amount,
            "rooms": ", ".join(f"{line.room_type.name} · {line.room_number or 'sans numéro'}" for line in b.lines.all()),
            "created_at": b.created_at} for b in rows])
    @transaction.atomic
    def patch(self, request):
        booking = Booking.objects.select_for_update().filter(pk=request.data.get("id")).first()
        if not booking: return Response({"detail": "Réservation introuvable."}, status=404)
        value = request.data.get("status")
        if value not in {"pending", "confirmed", "cancelled", "completed"}: return Response({"detail": "Statut invalide."}, status=400)
        if booking.status in {"cancelled", "completed"} and value != booking.status:
            return Response({"detail": "Cette réservation ne peut plus être réactivée ou modifiée."}, status=400)
        if value == "cancelled" and booking.status != "cancelled":
            for line in booking.lines.select_related("room_type"):
                for offset in range((booking.check_out-booking.check_in).days):
                    day = booking.check_in + timedelta(days=offset)
                    inv, _ = Inventory.objects.select_for_update().get_or_create(room_type=line.room_type, date=day, defaults={"available_units": line.room_type.total_units})
                    inv.available_units = min(line.room_type.total_units, inv.available_units + line.quantity)
                    inv.save(update_fields=["available_units"])
        booking.status = value; booking.save(update_fields=["status"])
        return Response({"id": booking.id, "status": booking.status})

class AdminUsers(AdminAPIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        User = get_user_model()
        return Response([{"id": u.id, "username": u.username, "first_name": u.first_name, "last_name": u.last_name,
            "email": u.email, "is_staff": u.is_staff, "is_active": u.is_active, "date_joined": u.date_joined,
            "bookings": u.bookings.count() if hasattr(u, "bookings") else 0} for u in User.objects.order_by("-date_joined")])
    def patch(self, request):
        User = get_user_model()
        user = User.objects.filter(pk=request.data.get("id")).first()
        if not user:
            return Response({"detail": "Utilisateur introuvable."}, status=404)
        if user.is_superuser:
            return Response({"detail": "Le compte super-administrateur ne peut pas être modifié ici."}, status=403)
        if "is_active" not in request.data or not isinstance(request.data.get("is_active"), bool):
            return Response({"detail": "État du compte invalide."}, status=400)
        user.is_active = request.data["is_active"]
        user.save(update_fields=["is_active"])
        return Response({"id": user.id, "is_active": user.is_active})

class AdminRooms(AdminAPIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        return Response([{"id": r.id, "hotel_id": r.hotel_id, "hotel": r.hotel.name, "city": r.hotel.city,
            "name": r.name, "description": r.description, "capacity": r.capacity, "price": r.price_per_night,
            "units": r.total_units, "physical_units": r.physical_rooms.filter(is_active=True).count(),
            "room_numbers": list(r.physical_rooms.filter(is_active=True).values_list("number", flat=True))}
            for r in RoomType.objects.select_related("hotel").order_by("hotel__name", "name")])
    def _save(self, request, room=None):
        data = request.data
        hotel = Hotel.objects.filter(pk=data.get("hotel_id", room.hotel_id if room else None)).first()
        if not hotel: return Response({"detail": "Sélectionnez un hôtel valide."}, status=400)
        name = str(data.get("name", room.name if room else "")).strip()
        if not name: return Response({"detail": "Le nom du type de chambre est obligatoire."}, status=400)
        try:
            capacity = int(data.get("capacity", room.capacity if room else 2))
            price = int(data.get("price", room.price_per_night if room else 0))
            numbers = data.get("room_numbers", None)
            if capacity < 1 or capacity > 30 or price < 0: raise ValueError()
            if numbers is not None and (not isinstance(numbers, list) or len(numbers) != len(set(str(n).strip() for n in numbers)) or any(not str(n).strip() for n in numbers)): raise ValueError()
        except (TypeError, ValueError): return Response({"detail": "Capacité, tarif ou liste de numéros invalide."}, status=400)
        if room:
            room.hotel=hotel; room.name=name; room.description=str(data.get("description", room.description))
            room.capacity=capacity; room.price_per_night=price
        else:
            room=RoomType(hotel=hotel,name=name,capacity=capacity,price_per_night=price,description=str(data.get("description","")))
        if numbers is not None: room.total_units=len(numbers)
        elif not room.pk: room.total_units=max(1,int(data.get("units",1)))
        room.save()
        if numbers is not None:
            wanted={str(n).strip() for n in numbers}
            existing={x.number:x for x in room.physical_rooms.all()}
            for number in wanted:
                obj=existing.get(number)
                if obj:
                    if not obj.is_active: obj.is_active=True; obj.save(update_fields=["is_active"])
                else: HotelRoom.objects.create(room_type=room,number=number)
            for number,obj in existing.items():
                if number not in wanted and not Booking.objects.filter(lines__room_unit=obj,status__in=["pending","confirmed"]).exists():
                    obj.is_active=False; obj.save(update_fields=["is_active"])
        return Response({"id": room.id, "name": room.name, "units": room.total_units}, status=200 if request.data.get("id") else 201)
    def post(self, request): return self._save(request)
    def patch(self, request):
        room=RoomType.objects.filter(pk=request.data.get("id")).first()
        if not room: return Response({"detail":"Type de chambre introuvable."},status=404)
        return self._save(request,room)
