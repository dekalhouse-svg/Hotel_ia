import os
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from booking.models import Hotel, RoomType, Inventory
from datetime import date, timedelta

class Command(BaseCommand):
    help = "Crée des données de démonstration HotelConnect AI"
    def handle(self, *args, **kwargs):
        User = get_user_model()
        admin_email = os.getenv("ADMIN_EMAIL", "").strip().lower()
        admin_password = os.getenv("ADMIN_PASSWORD", "")
        if admin_email and admin_password:
            from django.core.validators import validate_email
            validate_email(admin_email)
            admin = User.objects.filter(email__iexact=admin_email).first()
            if admin is None:
                username = admin_email[:150]
                if User.objects.filter(username=username).exists():
                    raise CommandError("Le nom d'utilisateur interne du compte ADMIN_EMAIL est déjà utilisé.")
                admin = User.objects.create_user(username=username, email=admin_email, password=admin_password)
            else:
                admin.email = admin_email
                admin.set_password(admin_password)
            admin.is_staff = True
            admin.is_superuser = True
            admin.is_active = True
            # The demo guest uses the reserved username "demo_client".
            # If an older deployment accidentally assigned that username to
            # the configured admin, free it before seeding the demo account.
            if admin.username == "demo_client":
                admin.username = f"hotelconnect_admin_{admin.pk}"
            admin.save()
            self.stdout.write(self.style.SUCCESS("Compte administrateur Render configuré."))
        else:
            self.stdout.write(self.style.WARNING("ADMIN_EMAIL ou ADMIN_PASSWORD absent : aucun compte administrateur n'a été créé ou modifié."))
        owner, _ = User.objects.get_or_create(username="demo_owner", defaults={"email": "demo_owner@hotelconnect.local"})
        owner.email = "demo_owner@hotelconnect.local"
        owner.set_password("OwnerDemo2026!")
        owner.save()
        guest, _ = User.objects.get_or_create(username="demo_client", defaults={"email": "client@hotelconnect.local"})
        guest.set_password("ClientDemo2026!")
        guest.save()
        samples = [
            ("Hôtel Marina Cotonou", "hotel-marina-cotonou", "Cotonou", "Boulevard de la Marina, Cotonou", "Un établissement contemporain proche du front de mer, avec piscine et restaurant.", "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=1200", 65000, 6.3654, 2.4183, ["Piscine", "Wi-Fi gratuit", "Restaurant", "Parking"]),
            ("Résidence Palmier", "residence-palmier", "Abomey-Calavi", "Route de Calavi, Abomey-Calavi", "Une résidence confortable pour les séjours professionnels et familiaux.", "https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=1200", 35000, 6.4482, 2.3557, ["Wi-Fi gratuit", "Parking", "Climatisation"]),
            ("Hôtel Palais Porto-Novo", "hotel-palais-porto-novo", "Porto-Novo", "Centre-ville, Porto-Novo", "Un hôtel accueillant pour découvrir la capitale et ses environs.", "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=1200", 42000, 6.4969, 2.6289, ["Restaurant", "Wi-Fi gratuit", "Bar"]),
        ]
        for name, slug, city, address, desc, img, price, lat, lon, amenities in samples:
            hotel, _ = Hotel.objects.get_or_create(slug=slug, defaults={"name": name, "city": city, "address": address, "description": desc, "image_url": img, "price_from": price, "rating": "4.5", "latitude": lat, "longitude": lon, "amenities": amenities, "owner": owner, "status": "approved"})
            for rname, capacity, rprice, units in [("Chambre double", 2, price, 5), ("Suite familiale", 4, price * 2, 2)]:
                room, _ = RoomType.objects.get_or_create(hotel=hotel, name=rname, defaults={"capacity": capacity, "price_per_night": rprice, "total_units": units, "description": "Chambre confortable avec salle de bain privative."})
                for n in range(90):
                    d = date.today() + timedelta(days=n)
                    Inventory.objects.get_or_create(room_type=room, date=d, defaults={"available_units": units})
        self.stdout.write(self.style.SUCCESS("Données de démonstration créées."))
