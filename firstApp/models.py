
import secrets

from django.conf import settings
from django.shortcuts import render

from django.contrib.auth.models import User
from django.db import models


class Category(models.Model):
    category_id = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.category_id} - {self.name}"


class Product(models.Model):
    product_id = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(max_length=200)

    brand = models.CharField(max_length=100)

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    quantity = models.IntegerField(default=0)

    description = models.TextField(blank=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_id} - {self.name}"


class UserProfile(models.Model):

    GENDER_CHOICES = [
        ("male", "Nam"),
        ("female", "Nữ"),
        ("other", "Khác"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True
    )

    date_of_birth = models.DateField(
        blank=True,
        null=True
    )

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        blank=True
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    address = models.CharField(
        max_length=255,
        blank=True
    )

    def __str__(self):
        return self.user.username



class CafeTable(models.Model):

    STATUS_CHOICES = [
        ("available", "Bàn trống"),
        ("occupied", "Có khách"),
        ("cleaning", "Chờ dọn"),
    ]

    table_number = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(
        max_length=100,
        blank=True
    )

    qr_token = models.CharField(
        max_length=100,
        unique=True,
        default=secrets.token_urlsafe
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bàn {self.table_number}"

    class Meta:
        ordering = ["table_number"]


class Order(models.Model):

    STATUS_CHOICES = [
        ("pending", "Chờ xác nhận"),
        ("confirmed", "Đã xác nhận"),
        ("shipping", "Đang giao"),
        ("preparing", "Đang chuẩn bị"),
        ("served", "Đã phục vụ"),
        ("completed", "Đã hoàn thành"),
        ("cancelled", "Đã hủy"),
    ]

    order_code = models.CharField(
        max_length=20,
        unique=True
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders"
    )

    table = models.ForeignKey(
        CafeTable,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders"
    )

    order_type = models.CharField(
        max_length=20,
        choices=[
            ("online", "Đặt hàng trực tuyến"),
            ("table", "Gọi món tại bàn"),
        ],
        default="online"
    )

    note = models.TextField(blank=True)

    is_paid = models.BooleanField(default=False)

    order_date = models.DateTimeField(auto_now_add=True)

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    def __str__(self):
        return self.order_code

    class Meta:
        ordering = ["-order_date"]


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    product_name = models.CharField(max_length=200)

    quantity = models.PositiveIntegerField(default=1)

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"

    @property
    def subtotal(self):
        return self.price * self.quantity

class QRLoginToken(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="qr_login_token"
    )

    token = models.CharField(
        max_length=100,
        unique=True,
        default=secrets.token_urlsafe
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"QR Login - {self.user.username}"




def admin_dashboard(request):
    categories = Category.objects.all()

    context = {
        'categories': categories,
        'total_categories': categories.count(),
    }

    return render(request, 'dashboard/index.html', context)

def admin_dashboard(request):
    categories = Category.objects.all()

    context = {
        'categories': categories,
        'total_categories': categories.count(),
    }

    return render(request, 'dashboard/index.html', context)