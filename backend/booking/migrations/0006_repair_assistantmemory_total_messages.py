from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("booking", "0005_merge_assistantmemory_and_request_key"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    sql='ALTER TABLE "booking_assistantmemory" ADD COLUMN IF NOT EXISTS "total_messages" integer NOT NULL DEFAULT 0;',
                    reverse_sql=migrations.RunSQL.noop,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name="assistantmemory",
                    name="total_messages",
                    field=models.PositiveIntegerField(default=0),
                ),
            ],
        ),
    ]
