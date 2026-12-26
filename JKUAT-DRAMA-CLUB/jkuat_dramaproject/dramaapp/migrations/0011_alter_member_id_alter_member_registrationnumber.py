
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("dramaapp", "0010_member_id"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    sql="""
                        ALTER TABLE dramaapp_member
                        DROP CONSTRAINT dramaapp_member_pke;

                        ALTER TABLE dramaapp_member
                        ALTER COLUMN registrationnumber DROP NOT NULL;

                        ALTER TABLE dramaapp_member
                        ADD CONSTRAINT dramaapp_member_registrationnumber_key
                        UNIQUE (registrationnumber);
                    """
                ),
            ],
            state_operations=[
                migrations.AlterField(
                    model_name="member",
                    name="registrationnumber",
                    field=models.CharField(
                        blank=True,
                        max_length=20,
                        null=True,
                        unique=True,
                    ),
                ),
            ],
        ),

        migrations.AlterField(
            model_name="member",
            name="id",
            field=models.BigAutoField(
                primary_key=True,
                serialize=False,
            ),
        ),
    ]
