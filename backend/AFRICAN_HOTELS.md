# Sélection d’hôtels en Afrique

La commande `python manage.py seed_african_hotels` crée ou actualise dix fiches dans la base de données Django configurée. Les fiches sont publiées dans la liste publique et leurs coordonnées alimentent les marqueurs Leaflet.

La sélection est éditoriale, pas un classement objectif. Les photos sont des URL distantes. Les tarifs, notes et équipements restent vides, car ils n’ont pas été vérifiés pour chaque établissement. Sans type de chambre, l’interface affiche que la réservation n’est pas encore configurée.

Depuis l’administration, les fiches peuvent être modifiées, y compris la photo, l’adresse, la latitude et la longitude. Les coordonnées acceptent six décimales et sont validées côté API.

## Références consultées

- [Royal Mansour Marrakech](https://www.royalmansour.com/en/marrakech/) — [adresse officielle](https://www.royalmansour.com/en/marrakech/contact/)
- [Giraffe Manor](https://www.thesafaricollection.com/properties/giraffe-manor/) — [fiche du Safari Collection avec GPS](https://stwetuproduction.blob.core.windows.net/azure-blob-resources-wetu-production/Resources/15435/giraffe_manor_fact_sheet1.pdf)
- [Wilderness Bisate](https://www.wildernessdestinations.com/africa/rwanda/volcanoes-national-park/bisate-lodge) — [fiche de localisation et GPS](https://www.inventtour.com/Documents/Wilderness%20Portfolio%20-%20information%20and%20fact%20sheets_3319.pdf)
- [&Beyond Ngorongoro Crater Lodge](https://www.andbeyond.com/our-lodges/africa/tanzania/ngorongoro/andbeyond-ngorongoro-crater-lodge/) — [fiche avec GPS](https://stwetuproduction.blob.core.windows.net/azure-blob-resources-wetu-production/Resources/13742%2FandBeyond_Ngorongoro_Crater_Lodge.pdf)
- [Sabi Sabi Earth Lodge](https://www.sabisabi.com/lodges/earth-lodge) — [directions et coordonnées officielles](https://www.sabisabi.com/application/files/6817/7314/1138/Getting_to_SabiSabi_2026-2027.pdf)
- [Singita Boulders Lodge](https://singita.com/lodge/singita-boulders-lodge/) — [directions et coordonnées](https://s3-eu-west-1.amazonaws.com/singitacdn/library/wp-content/uploads/Singita-Sabi-Sand-Driving-Directions-Times-via-Newington-Gate_2021.pdf)
- [The Victoria Falls Hotel](https://www.victoriafallshotel.com/)
- [Four Seasons Resort Seychelles](https://www.fourseasons.com/seychelles/)
- [The Oyster Box](https://www.oysterboxhotel.com/)
- [The Twelve Apostles Hotel and Spa](https://12apostleshotel.com/) — [directions et GPS](https://stwetuproduction.blob.core.windows.net/azure-blob-resources-wetu-production/Resources/225%2F12a_directions.pdf)
