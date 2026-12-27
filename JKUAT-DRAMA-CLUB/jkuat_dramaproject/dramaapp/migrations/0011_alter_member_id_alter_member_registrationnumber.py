
from django.db import migrations, models


class PromoteMemberPrimaryKey(migrations.operations.base.Operation):
    """
    Promote Member.id to the primary key while keeping
    registrationnumber as a nullable unique field.
    """

    reduces_to_sql = True
    reversible = False

    def state_forwards(self, app_label, state):
        pass

    def database_forwards(
        self, app_label, schema_editor, from_state, to_state
    ):
        old_model = from_state.apps.get_model("dramaapp", "Member")
        new_model = to_state.apps.get_model("dramaapp", "Member")

        connection = schema_editor.connection
        vendor = connection.vendor

        if vendor == "sqlite":
            schema_editor._remake_table(
                old_model,
                alter_fields=[
                    (
                        old_model._meta.get_field("registrationnumber"),
                        new_model._meta.get_field("registrationnumber"),
                    ),
                    (
                        old_model._meta.get_field("id"),
                        new_model._meta.get_field("id"),
                    ),
                ],
            )

        elif vendor == "postgresql":
            table = schema_editor.quote_name(old_model._meta.db_table)
            id_column = schema_editor.quote_name("id")
            reg_column = schema_editor.quote_name("registrationnumber")

            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT conname
                    FROM pg_constraint
                    WHERE conrelid = %s::regclass
                    AND contype = 'p'
                    """,
                    [old_model._meta.db_table],
                )
                primary_key = cursor.fetchone()

                if primary_key:
                    constraint = schema_editor.quote_name(primary_key[0])
                    cursor.execute(
                        f"ALTER TABLE {table} "
                        f"DROP CONSTRAINT {constraint}"
                    )

                cursor.execute(
                    f"ALTER TABLE {table} "
                    f"ALTER COLUMN {reg_column} DROP NOT NULL"
                )

                cursor.execute(
                    f"ALTER TABLE {table} "
                    f"ALTER COLUMN {id_column} SET NOT NULL"
                )

                cursor.execute(
                    f"ALTER TABLE {table} "
                    f"ADD CONSTRAINT dramaapp_member_registrationnumber_key "
                    f"UNIQUE ({reg_column})"
                )

                cursor.execute(
                    f"ALTER TABLE {table} "
                    f"ADD CONSTRAINT dramaapp_member_pkey "
                    f"PRIMARY KEY ({id_column})"
                )

                sequence = "dramaapp_member_id_seq"

                cursor.execute(
                    f"CREATE SEQUENCE IF NOT EXISTS {sequence}"
                )

                cursor.execute(
                    f"ALTER SEQUENCE {sequence} "
                    f"OWNED BY {table}.{id_column}"
                )

                cursor.execute(
                    f"ALTER TABLE {table} "
                    f"ALTER COLUMN {id_column} "
                    f"SET DEFAULT nextval('{sequence}')"
                )

                cursor.execute(
                    f"""
                    SELECT setval(
                        '{sequence}',
                        COALESCE(MAX(id), 1),
                        MAX(id) IS NOT NULL
                    )
                    FROM {table}
                    """
                )

        else:
            raise NotImplementedError(
                f"Database backend not supported: {vendor}"
            )

    def database_backwards(
        self, app_label, schema_editor, from_state, to_state
    ):
        raise NotImplementedError(
            "This migration cannot be reversed."
        )

    def describe(self):
        return "Promote Member.id to the primary key"


class Migration(migrations.Migration):

    dependencies = [
        ("dramaapp", "0010_member_id"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                PromoteMemberPrimaryKey(),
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
                migrations.AlterField(
                    model_name="member",
                    name="id",
                    field=models.BigAutoField(
                        primary_key=True,
                        serialize=False,
                    ),
                ),
            ],
        ),
    ]
