# Generated manually for persistent HotelConnect assistant memory.
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from booking.models import AssistantMemory as CurrentAssistantMemory


def ensure_assistant_memory_table(apps, schema_editor):
    table_name = CurrentAssistantMemory._meta.db_table
    with schema_editor.connection.cursor() as cursor:
        existing_tables = set(schema_editor.connection.introspection.table_names(cursor))
    if table_name not in existing_tables:
        schema_editor.create_model(CurrentAssistantMemory)


class Migration(migrations.Migration):
    dependencies = [
        ("booking", "0003_merge_booking_migrations"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    ensure_assistant_memory_table,
                    migrations.RunPython.noop,
                ),
            ],
            state_operations=[
                migrations.CreateModel(
                    name="AssistantMemory",
                    fields=[
                        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                        ("summary", models.TextField(blank=True, default="")),
                        ("recent_messages", models.JSONField(blank=True, default=list)),
                        ("total_messages", models.PositiveIntegerField(default=0)),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("updated_at", models.DateTimeField(auto_now=True)),
                        ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="assistant_memory", to=settings.AUTH_USER_MODEL)),
                    ],
                ),
            ],
        ),
    ]
