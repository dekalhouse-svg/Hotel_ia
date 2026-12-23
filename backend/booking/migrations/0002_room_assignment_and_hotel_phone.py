from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("booking", "0001_initial"),
    ]
    operations = [
        migrations.AddField(
            model_name="hotel",
            name="contact_phone",
            field=models.CharField(blank=True, max_length=30),
        ),
        migrations.AddField(
            model_name="bookingline",
            name="room_number",
            field=models.CharField(blank=True, max_length=30),
        ),
        migrations.CreateModel(
            name="HotelRoom",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.CharField(max_length=30)),
                ("is_active", models.BooleanField(default=True)),
                ("room_type", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="physical_rooms", to="booking.roomtype")),
            ],
            options={
                "ordering": ["number"],
                "unique_together": {("room_type", "number")},
            },
        ),
        migrations.AddField(
            model_name="bookingline",
            name="room_unit",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="booking_lines", to="booking.hotelroom"),
        ),
    ]
