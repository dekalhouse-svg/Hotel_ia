import logging
import json
from datetime import timedelta
from secrets import token_hex
from django.db import transaction
from django.db.models import Q
from django.utils.dateparse import parse_date
from django.utils import timezone
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import BasicAuthentication
from django.contrib.auth import get_user_model
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import Hotel, RoomType, Inventory, HotelRoom, Booking, BookingLine, Review, Favorite, PaymentRecord, Notification
from .serializers import HotelSerializer, BookingSerializer, ReviewSerializer, PaymentSerializer
from .assistant import get_assistant_answer, AssistantRateThrottle, refresh_assistant_memory
from .models import AssistantMemory

logger = logging.getLogger(__name__)

class EmailBasicAuthentication(BasicAuthentication):
    def authenticate_credentials(self, userid, password, request=None):
        User = get_user_model()
        identifier = (userid.decode("utf-8") if isinstance(userid, bytes) else str(userid)).strip()
        user = User.objects.filter(email__iexact=identifier).order_by("-is_superuser", "-is_staff").first()
        if user is None:
            from rest_framework.exceptions import AuthenticationFailed
            raise AuthenticationFailed("Identifiants incorrects.")
        return super().authenticate_credentials(user.get_username(), password, request)

class HotelList(generics.ListAPIView):
    serializer_class = HotelSerializer
    permission_classes = [AllowAny]
    def get_queryset(self):
        qs = Hotel.objects.filter(status="approved").prefetch_related("rooms")
        city = self.request.query_params.get("city")
        q = self.request.query_params.get("q")
        if city:
            qs = qs.filter(city__icontains=city)
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(address__icontains=q))
        return qs

class HotelDetail(generics.RetrieveAPIView):
    queryset = Hotel.objects.filter(status="approved").prefetch_related("rooms")
    serializer_class = HotelSerializer
    lookup_field = "slug"
    permission_classes = [AllowAny]

class BookingList(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Booking.objects.filter(guest=self.request.user).prefetch_related("lines", "lines__room_type")

class RoomAvailability(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        room_id = request.query_params.get("room_type_id")
        check_in = parse_date(request.query_params.get("check_in", ""))
        check_out = parse_date(request.query_params.get("check_out", ""))
        room = RoomType.objects.select_related("hotel").filter(pk=room_id, hotel__status="approved").first()
        if not room or not check_in or not check_out or check_in < timezone.localdate() or check_out <= check_in:
            return Response({"detail": "Choisissez un type de chambre et des dates valides."}, status=400)
        occupied = BookingLine.objects.filter(
            room_unit__isnull=False, room_type=room,
            booking__status__in=["pending", "confirmed"],
            booking__check_in__lt=check_out, booking__check_out__gt=check_in
        ).values_list("room_unit_id", flat=True)
        physical = list(HotelRoom.objects.filter(room_type=room, is_active=True).exclude(id__in=occupied).order_by("number").values("id", "number"))
        configured = HotelRoom.objects.filter(room_type=room, is_active=True).exists()
        inventory = []
        for offset in range((check_out-check_in).days):
            day = check_in + timedelta(days=offset)
            row = Inventory.objects.filter(room_type=room, date=day).first()
            inventory.append(row.available_units if row else room.total_units)
        available = min(inventory) if inventory else 0
        if configured:
            available = min(available, len(physical))
        return Response({"room_type_id": room.id, "available": max(0, available), "available_rooms": physical if configured else [], "physical_rooms_configured": configured})

class CreateBooking(APIView):
    permission_classes = [IsAuthenticated]
    @transaction.atomic
    def post(self, request):
        key = str(request.headers.get("Idempotency-Key") or request.data.get("request_key") or "").strip()
        if not key or len(key) > 80:
            return Response({"detail": "Clé de réservation manquante. Actualisez le formulaire puis réessayez."}, status=400)
        get_user_model().objects.select_for_update().get(pk=request.user.pk)
        existing = Booking.objects.filter(guest=request.user, request_key=key).first()
        if existing:
            return Response(BookingSerializer(existing).data, status=200)
        hotel_id = request.data.get("hotel_id")
        check_in = parse_date(request.data.get("check_in", ""))
        check_out = parse_date(request.data.get("check_out", ""))
        try:
            guests = int(request.data.get("guests", 1))
        except (TypeError, ValueError):
            return Response({"detail": "Nombre de voyageurs invalide."}, status=400)
        items = request.data.get("rooms", [])
        if not check_in or not check_out or check_in < timezone.localdate() or check_out <= check_in or not items or guests < 1:
            return Response({"detail": "Dates invalides ou déjà passées, ou aucune chambre sélectionnée."}, status=400)
        if (check_out-check_in).days > 30:
            return Response({"detail": "La durée maximale est de 30 nuits."}, status=400)
        hotel = Hotel.objects.select_for_update().filter(id=hotel_id, status="approved").first()
        if not hotel:
            return Response({"detail": "Hôtel introuvable."}, status=404)
        if len(items) != 1:
            return Response({"detail": "Choisissez une seule chambre par réservation."}, status=400)
        item = items[0]
        room = RoomType.objects.select_for_update().filter(id=item.get("room_type_id"), hotel=hotel).first()
        if not room or guests > room.capacity:
            return Response({"detail": "Type de chambre ou capacité invalide."}, status=400)
        room_unit_id = item.get("room_unit_id")
        nights = (check_out-check_in).days
        for offset in range(nights):
            day = check_in + timedelta(days=offset)
            inv, _ = Inventory.objects.select_for_update().get_or_create(room_type=room, date=day, defaults={"available_units": room.total_units})
            if inv.available_units < 1:
                return Response({"detail": "Hôtel plein pour ces dates, essayez un autre hôtel."}, status=409)
        physical_exists = HotelRoom.objects.filter(room_type=room, is_active=True).exists()
        physical_room = None
        if physical_exists:
            if not room_unit_id:
                return Response({"detail": "Sélectionnez un numéro de chambre disponible."}, status=400)
            physical_room = HotelRoom.objects.select_for_update().filter(pk=room_unit_id, room_type=room, is_active=True).first()
            if not physical_room:
                return Response({"detail": "Cette chambre n'est plus disponible. Choisissez-en une autre."}, status=409)
            conflict = BookingLine.objects.filter(room_unit=physical_room, booking__status__in=["pending", "confirmed"], booking__check_in__lt=check_out, booking__check_out__gt=check_in).exists()
            if conflict:
                return Response({"detail": "Cette chambre vient d'être réservée. Choisissez-en une autre."}, status=409)
        elif room_unit_id:
            return Response({"detail": "Ce numéro de chambre n'est pas valide."}, status=400)
        booking = Booking.objects.create(reference="HC-"+token_hex(4).upper(), request_key=key, guest=request.user, hotel=hotel, check_in=check_in, check_out=check_out, guests=guests, total_amount=room.price_per_night*nights)
        for offset in range(nights):
            inv = Inventory.objects.select_for_update().get(room_type=room, date=check_in+timedelta(days=offset))
            inv.available_units -= 1
            inv.save(update_fields=["available_units"])
        BookingLine.objects.create(booking=booking, room_type=room, room_unit=physical_room, room_number=physical_room.number if physical_room else "", quantity=1, unit_price=room.price_per_night, nights=nights)
        Notification.objects.create(user=request.user, title="Réservation confirmée", body=f"Votre réservation {booking.reference} est enregistrée. Paiement sur place.")
        return Response(BookingSerializer(booking).data, status=201)

class CancelBooking(APIView):
    permission_classes = [IsAuthenticated]
    @transaction.atomic
    def post(self, request, pk):
        booking = Booking.objects.select_for_update().filter(pk=pk, guest=request.user).first()
        if not booking:
            return Response({"detail": "Réservation introuvable."}, status=404)
        if booking.status == "cancelled":
            return Response({"detail": "Déjà annulée."}, status=400)
        if booking.status == "completed":
            return Response({"detail": "Une réservation terminée ne peut pas être annulée."}, status=400)
        for line in booking.lines.select_related("room_type"):
            for offset in range((booking.check_out - booking.check_in).days):
                day = booking.check_in + timedelta(days=offset)
                inv, _ = Inventory.objects.select_for_update().get_or_create(room_type=line.room_type, date=day, defaults={"available_units": line.room_type.total_units})
                inv.available_units = min(line.room_type.total_units, inv.available_units + line.quantity)
                inv.save(update_fields=["available_units"])
        booking.status = "cancelled"
        booking.save(update_fields=["status"])
        return Response({"detail": "Réservation annulée."})

class ReviewList(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Review.objects.filter(hotel_id=self.kwargs["hotel_id"]).select_related("user")
    def post(self, request, *args, **kwargs):
        hotel = Hotel.objects.filter(pk=self.kwargs["hotel_id"], status="approved").first()
        if not hotel:
            return Response({"detail": "Hôtel introuvable."}, status=404)
        if not Booking.objects.filter(guest=request.user, hotel=hotel, status__in=["confirmed", "completed"]).exists():
            return Response({"detail": "Un séjour réservé est nécessaire pour publier un avis."}, status=403)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user, hotel=hotel)
        return Response(serializer.data, status=201)

class FavoriteList(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        hotels = [f.hotel for f in Favorite.objects.filter(user=request.user).select_related("hotel")]
        return Response(HotelSerializer(hotels, many=True).data)
    def post(self, request):
        hotel = Hotel.objects.filter(pk=request.data.get("hotel_id"), status="approved").first()
        if not hotel:
            return Response({"detail": "Hôtel introuvable."}, status=404)
        fav, created = Favorite.objects.get_or_create(user=request.user, hotel=hotel)
        if not created:
            fav.delete()
            return Response({"saved": False})
        return Response({"saved": True}, status=201)

class MyNotifications(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        items = Notification.objects.filter(user=request.user).order_by("-created_at")[:50]
        return Response([{"id": n.id, "title": n.title, "body": n.body, "read": n.read, "created_at": n.created_at} for n in items])
    def post(self, request):
        Notification.objects.filter(user=request.user, read=False).update(read=True)
        return Response({"detail": "Notifications marquées comme lues."})

class MyPayments(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, booking_id):
        booking = Booking.objects.filter(pk=booking_id, hotel__owner=request.user).first()
        if not booking:
            return Response({"detail": "Réservation introuvable ou accès refusé."}, status=404)
        amount = int(request.data.get("amount", 0))
        already = sum(p.amount for p in booking.payments.all())
        if amount <= 0 or already + amount > booking.total_amount:
            return Response({"detail": "Montant encaissé invalide."}, status=400)
        record = PaymentRecord.objects.create(booking=booking, amount=amount, note=request.data.get("note", ""), received_by=request.user)
        paid = already + amount
        booking.payment_status = "paid" if paid == booking.total_amount else "partial"
        booking.save(update_fields=["payment_status"])
        return Response(PaymentSerializer(record).data, status=201)

class Dashboard(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = request.user
        if user.is_staff:
            return Response({"role": "admin", "hotels": Hotel.objects.count(), "pending_hotels": Hotel.objects.filter(status="pending").count(), "bookings": Booking.objects.count(), "users": get_user_model().objects.count()})
        owned = Hotel.objects.filter(owner=user)
        if owned.exists():
            return Response({"role": "owner", "hotels": owned.count(), "bookings": Booking.objects.filter(hotel__in=owned).count(), "revenue_recorded": sum(p.amount for p in PaymentRecord.objects.filter(booking__hotel__in=owned))})
        return Response({"role": "client", "bookings": Booking.objects.filter(guest=user).count(), "favorites": Favorite.objects.filter(user=user).count()})

def _assistant_account_context(user):
    """Build a private, read-only snapshot of the authenticated client account."""
    if not user or not user.is_authenticated:
        return ""
    full_name = " ".join(part for part in [user.first_name, user.last_name] if part).strip() or user.get_username()
    total_count = Booking.objects.filter(guest=user).count()
    status_counts = {label: Booking.objects.filter(guest=user, status=value).count() for value, label in Booking.STATUS}
    bookings = list(Booking.objects.filter(guest=user).select_related('hotel').prefetch_related('lines__room_type', 'payments').order_by('-created_at')[:100])
    rows = []
    for booking in bookings:
        recorded_paid = sum(payment.amount for payment in booking.payments.all())
        paid_amount = booking.total_amount if booking.payment_status == "paid" else min(recorded_paid, booking.total_amount)
        remaining = max(0, booking.total_amount - paid_amount)
        rooms = ", ".join("{} (x{})".format(line.room_type.name, line.quantity) for line in booking.lines.all()) or "Non précisé"
        rows.append("- Référence {} | Hôtel : {}, {} | Arrivée : {} | Départ : {} | Voyageurs : {} | Chambre(s) : {} | Statut : {} ({}) | Paiement : {} ({}) | Total : {} | Déjà payé/enregistré : {} | Solde restant : {} | Créée le : {}".format(booking.reference, booking.hotel.name, booking.hotel.city, booking.check_in.isoformat(), booking.check_out.isoformat(), booking.guests, rooms, booking.get_status_display(), booking.status, booking.get_payment_status_display(), booking.payment_status, booking.total_amount, paid_amount, remaining, timezone.localtime(booking.created_at).date().isoformat()))
    return chr(10).join([
        "Nom du client : {}".format(full_name),
        "Nombre total de réservations sur le compte : {}".format(total_count),
        "Réservations par statut : {}".format(json.dumps(status_counts, ensure_ascii=False)),
        "Date locale du serveur : {}".format(timezone.localdate().isoformat()),
        "Montants exprimés dans la devise configurée par la plateforme (ne pas inventer de devise).",
        "Détail des réservations les plus récentes (maximum 100) :",
        chr(10).join(rows) if rows else "Aucune réservation enregistrée pour ce compte."
    ])

class GuidedAssistant(APIView):
    permission_classes = [AllowAny]
    authentication_classes = [EmailBasicAuthentication]
    throttle_classes = [AssistantRateThrottle]

    def post(self, request):
        message = request.data.get("message")
        if not isinstance(message, str) or not message.strip():
            return Response({"detail": "Veuillez saisir un message."}, status=400)
        message = message.strip()
        if len(message) > 2000:
            return Response({"detail": "Votre message est trop long (maximum 2 000 caractères)."}, status=400)
        history = request.data.get("history", [])
        if not isinstance(history, list):
            history = []
        memory = None
        memory_summary = ""
        account_context = ""
        if request.user and request.user.is_authenticated:
            try:
                memory, _ = AssistantMemory.objects.get_or_create(user=request.user)
                history = memory.recent_messages[-12:]
                memory_summary = memory.summary
            except Exception:
                # The chat must remain available even if the optional memory table is unavailable.
                logger.exception("HotelConnect assistant: unable to load persistent memory")
                memory = None
            try:
                account_context = _assistant_account_context(request.user)
            except Exception:
                # Never turn an account-context issue into an unhandled HTTP 500.
                logger.exception("HotelConnect assistant: unable to build private account context")
                account_context = ""
        try:
            answer, error = get_assistant_answer(message, history, memory_summary, account_context)
        except Exception:
            logger.exception("HotelConnect assistant: unexpected provider/runtime error")
            return Response({"detail": "Le service IA rencontre une erreur technique. Réessayez dans quelques instants.", "code": "assistant_runtime_error"}, status=502)
        if error == "missing_key":
            return Response({"detail": "L'assistante est momentanément indisponible."}, status=503)
        if error == "provider_http_429":
            return Response({"detail": "Le service IA est très sollicité pour le moment. Réessayez dans quelques instants."}, status=503, headers={"Retry-After": "10"})
        if error == "provider_http_402":
            return Response({"detail": "Le quota du fournisseur IA est épuisé. L'équipe technique doit vérifier les crédits du service."}, status=503)
        if error:
            return Response({"detail": "L'assistante rencontre actuellement un problème de connexion. Réessayez dans quelques instants."}, status=502)
        if not isinstance(answer, str) or not answer.strip() or answer.strip().lower() in {"none", "null", "undefined"}:
            return Response({"detail": "Je rencontre un problème pour formuler ma réponse. Veuillez réessayer."}, status=502)
        answer = answer.strip()
        if memory is not None:
            try:
                updated = [*history, {"role": "user", "content": message}, {"role": "assistant", "content": answer}]
                memory.recent_messages = updated[-20:]
                memory.total_messages += 2
                if memory.total_messages >= 10 and memory.total_messages % 10 == 0:
                    memory.summary = refresh_assistant_memory(memory.summary, updated)
                    memory.recent_messages = updated[-8:]
                memory.save(update_fields=["summary", "recent_messages", "total_messages", "updated_at"])
            except Exception:
                # A persistence failure must not discard a valid AI answer.
                logger.exception("HotelConnect assistant: unable to save persistent memory")
        return Response({"intent": "ai_assistant", "answer": answer, "fallback": False})


class ProfileUpdate(APIView):
    authentication_classes = [EmailBasicAuthentication]
    permission_classes = [IsAuthenticated]
    def patch(self, request):
        user = request.user
        first_name = str(request.data.get("first_name", user.first_name)).strip()
        last_name = str(request.data.get("last_name", user.last_name)).strip()
        email = str(request.data.get("email", user.email)).strip().lower()
        try:
            validate_email(email)
        except ValidationError:
            return Response({"detail": "Veuillez saisir une adresse e-mail valide."}, status=400)
        user.first_name = first_name[:150]
        user.last_name = last_name[:150]
        if get_user_model().objects.filter(email__iexact=email).exclude(pk=user.pk).exists():
            return Response({"detail": "Cette adresse e-mail est déjà associée à un compte."}, status=409)
        user.email = email
        user.save(update_fields=["first_name", "last_name", "email"])
        return Response({"user": {"username": user.username, "first_name": user.first_name, "last_name": user.last_name, "email": user.email}})



class RegisterAccount(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    def post(self, request):
        User = get_user_model()
        email = str(request.data.get("email", "")).strip().lower()
        password = str(request.data.get("password", ""))
        first_name = str(request.data.get("first_name", "")).strip()
        last_name = str(request.data.get("last_name", "")).strip()
        if len(password) < 8:
            return Response({"detail": "Le mot de passe doit contenir au moins 8 caractères."}, status=400)
        try:
            validate_email(email)
        except ValidationError:
            return Response({"detail": "Veuillez saisir une adresse e-mail valide."}, status=400)
        if User.objects.filter(email__iexact=email).exists():
            return Response({"detail": "Cette adresse e-mail est déjà associée à un compte."}, status=409)
        internal_username = email if len(email) <= 150 else email[:130] + token_hex(8)
        user = User.objects.create_user(username=internal_username, email=email, password=password,
                                        first_name=first_name[:150], last_name=last_name[:150])
        return Response({"created": True, "email": user.email}, status=201)

class AuthCheck(APIView):
    authentication_classes = [EmailBasicAuthentication]
    permission_classes = [IsAuthenticated]
    def post(self, request):
        return Response({"authenticated": True, "username": request.user.username, "is_staff": request.user.is_staff, "user": {"username": request.user.username, "first_name": request.user.first_name, "last_name": request.user.last_name, "email": request.user.email}})


class AssistantMemoryView(APIView):
    authentication_classes = [EmailBasicAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        memory, _ = AssistantMemory.objects.get_or_create(user=request.user)
        return Response({"has_memory": bool(memory.summary or memory.recent_messages), "updated_at": memory.updated_at})

    def delete(self, request):
        AssistantMemory.objects.filter(user=request.user).delete()
        return Response({"deleted": True, "detail": "La mémoire de votre assistante a été effacée."})
