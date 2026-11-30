
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile


class RegisterForm(UserCreationForm):

    full_name = forms.CharField(
        required=True,
        label="Họ và tên",
        max_length=150
    )


    class Meta:
        model = User
        fields = [
            "full_name",
            "username",
            "password1",
            "password2",
        ]

    def save(self, commit=True):
        user = super().save(commit=False)

        user.first_name = self.cleaned_data["full_name"]

        if commit:
            user.save()

            UserProfile.objects.get_or_create(user=user)

        return user


from django import forms
from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "product_id",
            "name",
            "brand",
            "category",
            "image",
            "price",
            "quantity",
            "description",
        ]

        labels = {
            "product_id": "Mã sản phẩm",
            "name": "Tên sản phẩm",
            "brand": "Thương hiệu",
            "category": "Danh mục",
            "image": "Ảnh sản phẩm",
            "price": "Giá bán",
            "quantity": "Số lượng tồn kho",
            "description": "Mô tả sản phẩm",
        }

        widgets = {
            "product_id": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ví dụ: CF001",
            }),
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nhập tên sản phẩm",
            }),
            "brand": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nhập thương hiệu",
            }),
            "category": forms.Select(attrs={
                "class": "form-control",
            }),
            "image": forms.ClearableFileInput(attrs={
                "class": "form-control",
            }),
            "price": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
                "step": "1000",
            }),
            "quantity": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Mô tả sản phẩm...",
            }),
        }
