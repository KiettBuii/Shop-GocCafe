
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("firstApp", "0005_remove_qrlogintoken_expires_at_and_more"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    sql="""
                        CREATE TABLE new_qrlogintoken (
                            id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
                            created_at DATETIME NOT NULL,
                            token VARCHAR(100) NOT NULL UNIQUE,
                            user_id INTEGER NOT NULL UNIQUE
                                REFERENCES auth_user(id)
                                DEFERRABLE INITIALLY DEFERRED
                        );

                        DROP TABLE firstApp_qrlogintoken;

                        ALTER TABLE new_qrlogintoken
                        RENAME TO firstApp_qrlogintoken;

                        CREATE INDEX
                        firstApp_qrlogintoken_user_id_254c4b01
                        ON firstApp_qrlogintoken(user_id);
                    """,
                    reverse_sql=migrations.RunSQL.noop,
                ),
            ],
            state_operations=[],
        ),
    ]
