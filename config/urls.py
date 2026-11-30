"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import path
from django.views.generic import RedirectView
from firstApp import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "accounts/login/",
     RedirectView.as_view(url="login/", permanent=False),
    ),
    path("", views.index, name="index"),
    path("auth/", views.auth, name="auth"),
    path("about/", views.about, name="about"),
    path("menu/", views.menu, name="menu"),
    path('product_detail/<int:pk>/',views.product_detail,name='product_detail'),
    path("services/", views.services, name="services"),
    path("checkout/", views.checkout, name="checkout"),
# login , register, logout và profile:
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("profile/", views.profile_view, name="profile"),
    path("logout/",views.logout_view, name="logout"),
    path("qr-login/", views.qr_login, name="qr_login"),
    path("dashboard/",views.admin_dashboard,name="admin_dashboard"),
    path("dashboard/products/",views.dashboard_products,name="dashboard_products"),
    path("dashboard/products/add/",views.dashboard_product_add,name="dashboard_product_add"),
    path("dashboard/products/<int:pk>/edit/",views.dashboard_product_edit,name="dashboard_product_edit"),
    path("dashboard/products/<int:pk>/delete/",views.dashboard_product_delete,name="dashboard_product_delete"),

    # QUẢN LÝ BÀN
    path(
        "dashboard/tables/",
        views.dashboard_tables,
        name="dashboard_tables"
    ),

    path(
        "dashboard/tables/add/",
        views.dashboard_table_add,
        name="dashboard_table_add"
    ),

    path(
        "dashboard/tables/<int:pk>/qr/",
        views.dashboard_table_qr,
        name="dashboard_table_qr"
    ),

    # KHÁCH HÀNG GỌI MÓN BẰNG QR
    path(
        "order/table/<str:token>/",
        views.table_menu,
        name="table_menu"
    ),

    path(
        "order/table/<str:token>/checkout/",
        views.table_checkout,
        name="table_checkout"
    ),

    # DASHBOARD NHẬN ĐƠN TẠI BÀN
    path(
        "dashboard/table-orders/",
        views.dashboard_table_orders,
        name="dashboard_table_orders"
    ),
path(
    "dashboard/table-orders/<int:pk>/delete/",
    views.dashboard_table_order_delete,
    name="dashboard_table_order_delete"
),
    path(
        "dashboard/table-orders/<int:pk>/update/",
        views.dashboard_table_order_update,
        name="dashboard_table_order_update"
    ),
path(
    "dashboard/tables/<int:pk>/reset/",
    views.dashboard_table_reset,
    name="dashboard_table_reset"
),
path(
    "dashboard/products/<int:pk>/edit/",
    views.product_edit,
    name="product_edit"
),
path(
    "dashboard/products/add/",
    views.dashboard_product_add,
    name="dashboard_product_add"
),

path(
    "dashboard/orders/",
    views.online_orders,
    name="online_orders"
),

path(
    "dashboard/orders/<int:pk>/",
    views.order_detail,
    name="order_detail"
),
]
# Thêm vào để có hình ảnh
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
