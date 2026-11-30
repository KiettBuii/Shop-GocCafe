from django.contrib import admin
from .models import Category, Product, UserProfile


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "category_id",
        "name",
        "description",
    )

    search_fields = (
        "category_id",
        "name",
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "product_id",
        "name",
        "brand",
        "category",
        "price",
        "quantity",
        "created_at",
    )

    list_filter = (
        "category",
        "brand",
    )

    search_fields = (
        "product_id",
        "name",
        "brand",
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'phone',
        'address',
        'gender')
    def delete_queryset(self, request, queryset):
        for product in queryset.iterator():
            self.delete_model(request, product)
