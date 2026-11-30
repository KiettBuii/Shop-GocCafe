
import secrets

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def convert_qr_tokens(apps, schema_editor):
    QRLoginToken = apps.get_model("firstApp", "QRLoginToken")

    # Nếu một user có nhiều QR cũ, chỉ giữ bản ghi mới nhất.
    user_ids = (
        QRLoginToken.objects
        .values_list("user_id", flat=True)
        .distinct()
    )

    for user_id in user_ids:
        records = QRLoginToken.objects.filter(
            user_id=user_id
        ).order_by("-created_at", "-pk")

        # Xóa các QR cũ bị trùng của cùng tài khoản.
        records.exclude(pk=records.first().pk).delete()

    # Tạo token mới cho các bản ghi còn lại.
    for record in QRLoginToken.objects.all():
        record.token_hash = secrets.token_urlsafe(32)
        record.save(update_fields=["token_hash"])


class Migration(migrations.Migration):

    dependencies = [
        ("firstApp", "0003_qrlogintoken"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(
            convert_qr_tokens,
            migrations.RunPython.noop
        ),

        migrations.RenameField(
            model_name="qrlogintoken",
            old_name="token_hash",
            new_name="token",
        ),

        migrations.AlterField(
            model_name="qrlogintoken",
            name="token",
            field=models.CharField(
                max_length=100,
                unique=True,
                default=secrets.token_urlsafe
            ),
        ),

        migrations.AlterField(
            model_name="qrlogintoken",
            name="user",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="qr_login_token",
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.RemoveField(
            model_name="qrlogintoken",
            name="expires_at",
        ),

        migrations.RemoveField(
            model_name="qrlogintoken",
            name="is_used",
        ),
    ]
