from django.db import migrations


def ensure_request_key_column(apps, schema_editor):
    Booking = apps.get_model("booking", "Booking")
    table_name = Booking._meta.db_table
    with schema_editor.connection.cursor() as cursor:
        columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(cursor, table_name)
        }
    field = Booking._meta.get_field("request_key")
    if field.column not in columns:
        schema_editor.add_field(Booking, field)


class Migration(migrations.Migration):
    dependencies = [("booking", "0003_merge_booking_migrations")]

    operations = [
        migrations.RunPython(ensure_request_key_column, migrations.RunPython.noop),
    ]
