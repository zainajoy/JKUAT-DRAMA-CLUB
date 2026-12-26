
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
                        ALTER TABLE public.dramaapp_member
                        DROP CONSTRAINT IF EXISTS dramaapp_member_pke;
                    """
                ),
                migrations.RunSQL(
                    sql="""
                        ALTER TABLE public.dramaapp_member
                        ALTER COLUMN registrationnumber DROP NOT NULL;
                    """
                ),
                migrations.RunSQL(
                    sql="""
                        ALTER TABLE public.dramaapp_member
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

