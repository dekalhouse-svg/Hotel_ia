from django.core.management.base import BaseCommand

from booking.models import Hotel


HOTELS = [
    {
        "name": "Royal Mansour Marrakech",
        "slug": "royal-mansour-marrakech",
        "city": "Marrakech, Maroc",
        "address": "Rue Abou El Abbas Sebti, Marrakech 40000, Maroc",
        "description": "Palace hôtelier au cœur de Marrakech, connu pour ses riads privés et ses jardins.",
        "image_url": "https://www.royalmansour.com/wp-content/uploads/2023/05/RM-2-1-15.jpg.webp",
        "latitude": 31.625720,
        "longitude": -7.998650,
    },
    {
        "name": "Giraffe Manor",
        "slug": "giraffe-manor-nairobi",
        "city": "Nairobi, Kenya",
        "address": "Gogo Falls Road, Lang'ata, Nairobi, Kenya",
        "description": "Manoir hôtelier historique situé dans la forêt de Langata, à Nairobi.",
        "image_url": "https://cdn.sanity.io/images/s82b6z49/production/6886b75945d3049f8897e9e23603cd55eac42479-1600x1067.webp?auto=format&q=85&w=1600",
        "latitude": -1.376720,
        "longitude": 36.745019,
    },
    {
        "name": "Wilderness Bisate",
        "slug": "wilderness-bisate-rwanda",
        "city": "Kinigi, Rwanda",
        "address": "Bisate, Kinigi, district de Musanze, Rwanda",
        "description": "Lodge situé au bord du parc national des Volcans, dans le nord du Rwanda.",
        "image_url": "https://www.wildernessdestinations.com/media/guebj5vt/wilderness-bisate-villas-rwanda-volcanoes-national-park.jpg",
        "latitude": -1.444003,
        "longitude": 29.525967,
    },
    {
        "name": "&Beyond Ngorongoro Crater Lodge",
        "slug": "andbeyond-ngorongoro-crater-lodge",
        "city": "Ngorongoro, Tanzanie",
        "address": "Ngorongoro Conservation Area, Tanzanie",
        "description": "Lodge safari situé sur le rebord sud-ouest du cratère de Ngorongoro.",
        "image_url": "https://www.andbeyond.com/wp-content/uploads/sites/5/Render-Ngorongoro-Crater-Lodge-Aerial-View.jpg",
        "latitude": -3.239267,
        "longitude": 35.496933,
    },
    {
        "name": "Sabi Sabi Earth Lodge",
        "slug": "sabi-sabi-earth-lodge",
        "city": "Sabi Sand, Afrique du Sud",
        "address": "Sabi Sabi Private Game Reserve, Mpumalanga, Afrique du Sud",
        "description": "Lodge de safari à l'architecture organique, dans la réserve privée Sabi Sabi.",
        "image_url": "https://www.sabisabi.com/application/files/6117/3452/3768/sabi-sabi-earth-lodge-entrance-evening.jpg?d=0&fID=36279",
        "latitude": -24.946000,
        "longitude": 31.469950,
    },
    {
        "name": "Singita Boulders Lodge",
        "slug": "singita-boulders-lodge",
        "city": "Sabi Sand, Afrique du Sud",
        "address": "Singita Private Game Reserve, Sabi Sand, Mpumalanga, Afrique du Sud",
        "description": "Lodge de safari installé près de la Sand River, dans la réserve Sabi Sand.",
        "image_url": "https://images.ctfassets.net/wds1hqrprqxb/53qa6WqWZOLK7yVa2C4C6Q/84a9cb4e7d3de489ab956d2dd475c167/Boulders_Activities_Pool_Slider2.jpg?fl=progressive&fm=jpg&h=801&q=95&w=1200",
        "latitude": -24.786250,
        "longitude": 31.428997,
    },
    {
        "name": "The Victoria Falls Hotel",
        "slug": "victoria-falls-hotel",
        "city": "Victoria Falls, Zimbabwe",
        "address": "1 Mallet Drive, Victoria Falls, Zimbabwe",
        "description": "Hôtel historique situé près des chutes Victoria et du pont des chutes.",
        "image_url": "https://dynamic-media-cdn.tripadvisor.com/media/photo-o/31/6e/93/56/caption.jpg?h=1100&s=1&w=1100",
        "latitude": -17.930700,
        "longitude": 25.842600,
    },
    {
        "name": "Four Seasons Resort Seychelles",
        "slug": "four-seasons-resort-seychelles",
        "city": "Mahé, Seychelles",
        "address": "Petite Anse, Baie Lazare, Mahé, Seychelles",
        "description": "Resort de villas situé à Petite Anse, sur la côte sud-ouest de Mahé.",
        "image_url": "https://my-blend.com/cdn/shop/files/MYBLEND_SPA_SEYCHELLES_SPA3_MAHE.jpg?crop=center&height=720&v=1765191115&width=720",
        "latitude": -4.755634,
        "longitude": 55.464832,
    },
    {
        "name": "The Oyster Box",
        "slug": "the-oyster-box-umhlanga",
        "city": "Umhlanga, Afrique du Sud",
        "address": "2 Lighthouse Road, Umhlanga, 4320, Afrique du Sud",
        "description": "Hôtel en bord de mer à Umhlanga, en face du phare historique de la ville.",
        "image_url": "https://prod-media.redcarnationhotels.com/media/v01hba05/oyster-box-durban-south-africa-the-oyster-box-ocean-pool.jpg",
        "latitude": -29.728060,
        "longitude": 31.087220,
    },
    {
        "name": "The Twelve Apostles Hotel and Spa",
        "slug": "twelve-apostles-hotel-cape-town",
        "city": "Cape Town, Afrique du Sud",
        "address": "Victoria Road, Camps Bay, Cape Town, Afrique du Sud",
        "description": "Hôtel côtier de Camps Bay, au pied de la chaîne des Twelve Apostles.",
        "image_url": "https://prod-media.redcarnationhotels.com/media/2kehou4j/the-twelve-apostles-exterior-4.jpg",
        "latitude": -33.983158,
        "longitude": 18.358731,
    },
]


class Command(BaseCommand):
    help = "Ajoute ou actualise une sélection de dix hôtels d'Afrique."

    def handle(self, *args, **options):
        created = 0
        updated = 0
        for data in HOTELS:
            hotel, was_created = Hotel.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    **data,
                    "price_from": 0,
                    "rating": 0,
                    "amenities": [],
                    "owner": None,
                    "status": "approved",
                },
            )
            created += int(was_created)
            updated += int(not was_created)
        self.stdout.write(self.style.SUCCESS(f"Sélection africaine enregistrée : {created} créée(s), {updated} actualisée(s)."))
