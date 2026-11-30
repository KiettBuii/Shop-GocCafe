import json
import uuid

import qrcode
import base64
from io import BytesIO
from decimal import Decimal
from django.http import JsonResponse
from django.urls import reverse

from firstApp.models import Product, Order, OrderItem, UserProfile, QRLoginToken, CafeTable
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from firstApp.form import RegisterForm, ProductForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum
from django.db.models import Q
from firstApp.models import Category

from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST

def index(request):
        return render(request, "index.html")

def services(request):

    # Lấy các bàn đang hoạt động trong quán
    tables = CafeTable.objects.filter(
        is_active=True
    ).order_by("table_number")

    # Thống kê trạng thái bàn
    total_tables = tables.count()

    available_tables = tables.filter(
        status="available"
    ).count()

    occupied_tables = tables.filter(
        status="occupied"
    ).count()

    cleaning_tables = tables.filter(
        status="cleaning"
    ).count()

    # Tạo danh sách bàn kèm QR
    table_list = []

    for table in tables:

        # Tạo URL gọi món riêng cho từng bàn
        menu_url = reverse(
            "table_menu",
            kwargs={"token": table.qr_token}
        )

        # Chuyển URL thành đường dẫn đầy đủ
        full_menu_url = request.build_absolute_uri(menu_url)

        # Tạo QR từ URL của bàn
        qr = qrcode.make(full_menu_url)

        # Chuyển QR thành ảnh PNG
        buffer = BytesIO()
        qr.save(buffer, format="PNG")

        # Mã hóa ảnh sang Base64
        qr_base64 = base64.b64encode(
            buffer.getvalue()
        ).decode("utf-8")

        # Lưu dữ liệu bàn
        table_list.append({
            "table": table,
            "menu_url": menu_url,
            "qr_code": qr_base64,
        })

    # Dữ liệu truyền sang template
    context = {
        "tables": table_list,
        "total_tables": total_tables,
        "available_tables": available_tables,
        "occupied_tables": occupied_tables,
        "cleaning_tables": cleaning_tables,
    }

    return render(
        request,
        "services.html",
        context
    )
def menu(request):
        products = Product.objects.all()
        return render(request, "dashboard/menu.html", {
            "products": products
        })
def product_detail(request, pk):

        product = get_object_or_404(Product, pk=pk)

        return render(request, "product_detail.html", {
            "product": product
        })
def auth(request):
        return render(request, "auth.html")
def about(request):
        return render(request, "about.html")





def login_view(request):

        if request.user.is_authenticated:
            if request.user.is_staff:
                return redirect("admin_dashboard")
            return redirect("profile")

        if request.method == "POST":

            username = request.POST.get("username")
            password = request.POST.get("password")

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:

                login(request, user)

                if request.POST.get("remember"):
                    request.session.set_expiry(1209600)
                else:
                    request.session.set_expiry(0)

                messages.success(
                    request,
                    "Đăng nhập thành công!"
                )

                # Nếu là Admin
                if user.is_staff:
                    return redirect("admin_dashboard")

                # Nếu là khách hàng
                return redirect("profile")

            messages.error(
                request,
                "Tên đăng nhập hoặc mật khẩu không đúng!"
            )

        return render(request, "login.html")



def register_view(request):

        if request.user.is_authenticated:
            return redirect("profile")

        if request.method == "POST":

            form = RegisterForm(
                request.POST,
                request.FILES
            )

            if form.is_valid():

                user = form.save()

                login(request, user)

                messages.success(
                    request,
                    "Đăng ký tài khoản thành công!"
                )

                return redirect("profile")

            else:
                messages.error(
                    request,
                    "Đăng ký thất bại. Vui lòng kiểm tra lại thông tin!"
                )

        else:
            form = RegisterForm()

        return render(
            request,
            "register.html",
            {
                "form": form
            }
        )
def create_qr_login(user):

        # Lấy QR đã tồn tại hoặc tạo QR mới
        qr_token, created = QRLoginToken.objects.get_or_create(
            user=user
        )

        # Tạo ảnh QR từ token cố định
        qr = qrcode.make(qr_token.token)

        buffer = BytesIO()

        qr.save(buffer, format="PNG")

        qr_base64 = base64.b64encode(
            buffer.getvalue()
        ).decode("utf-8")

        return qr_base64
@login_required(login_url="login")
def profile_view(request):
        user = request.user

        user_profile, created = UserProfile.objects.get_or_create(
            user=user
        )

        orders = Order.objects.filter(
            user=user
        ).prefetch_related("items")

        qr_code = create_qr_login(user)

        return render(request, "profile.html", {
            "user": user,
            "user_profile": user_profile,
            "orders": orders,
            "qr_code": qr_code
        })
def qr_login(request):
        if request.method != "POST":
            return JsonResponse({
                "success": False,
                "message": "Phương thức không hợp lệ!"
            }, status=405)

        raw_token = request.POST.get("token", "").strip()

        if not raw_token:
            return JsonResponse({
                "success": False,
                "message": "Mã QR không hợp lệ!"
            }, status=400)

        try:
            qr_token = QRLoginToken.objects.select_related("user").get(
                token=raw_token
            )

            user = qr_token.user

            if not user.is_active:
                return JsonResponse({
                    "success": False,
                    "message": "Tài khoản đã bị khóa!"
                }, status=403)

            login(
                request,
                user,
                backend="django.contrib.auth.backends.ModelBackend"
            )

            return JsonResponse({
                "success": True,
                "message": "Đăng nhập thành công!",
                "redirect_url": "/profile/"
            })

        except QRLoginToken.DoesNotExist:
            return JsonResponse({
                "success": False,
                "message": "Không tìm thấy mã QR!"
            }, status=404)
@login_required(login_url="login")
def logout_view(request):

        logout(request)

        messages.success(
            request,
            "Bạn đã đăng xuất thành công!"
        )

        return redirect("login")
@login_required(login_url="login")
def checkout(request):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "Phương thức không hợp lệ!"
        }, status=405)

    try:
        data = json.loads(request.body)
        items = data.get("items", [])

        if not items:
            return JsonResponse({
                "success": False,
                "message": "Giỏ hàng đang trống!"
            }, status=400)

        with transaction.atomic():

            total_amount = Decimal("0")

            order = Order.objects.create(
                order_code="GC" + uuid.uuid4().hex[:8].upper(),
                user=request.user,
                total_amount=0,
                status="confirmed"
            )

            for item in items:

                product_id = item.get("id")
                quantity = int(item.get("quantity", 0))

                if not product_id or quantity <= 0:
                    raise ValueError(
                        "ID hoặc số lượng sản phẩm không hợp lệ!"
                    )

                product = Product.objects.get(
                    pk=product_id
                )

                price = product.price

                subtotal = price * quantity
                total_amount += subtotal

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    quantity=quantity,
                    price=price
                )


            order.total_amount = total_amount
            order.save()

        return JsonResponse({
            "success": True,
            "message": "Đặt hàng thành công!",
            "order_code": order.order_code,
            "redirect_url": "/profile/#order-history"
        })

    except Product.DoesNotExist:

        return JsonResponse({
            "success": False,
            "message": "Sản phẩm không tồn tại trong database!"
        }, status=404)

    except (ValueError, TypeError, json.JSONDecodeError):

        return JsonResponse({
            "success": False,
            "message": "Dữ liệu đơn hàng không hợp lệ!"
        }, status=400)

    except Exception as e:

        return JsonResponse({
            "success": False,
            "message": "Đặt hàng thất bại: " + str(e)
        }, status=500)




def is_admin(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_admin, login_url="/login/")
def admin_dashboard(request):

    total_products = Product.objects.count()
    total_categories = Category.objects.count()

    # LẤY DANH SÁCH DANH MỤC
    categories = Category.objects.all()

    total_orders = Order.objects.count()

    total_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    pending_orders = Order.objects.filter(
        status="pending"
    ).count()

    completed_orders = Order.objects.filter(
        status="completed"
    ).count()

    revenue = Order.objects.filter(
        status="completed"
    ).aggregate(
        total=Sum("total_amount")
    )["total"] or Decimal("0")

    recent_orders = Order.objects.select_related(
        "user"
    ).order_by("-order_date")[:10]

    recent_products = Product.objects.select_related(
        "category"
    ).order_by("-created_at")[:8]

    low_stock_products = Product.objects.filter(
        quantity__lte=5
    ).order_by("quantity")[:8]

    recent_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).order_by("-date_joined")[:8]

    # THỐNG KÊ BÀN CAFE
    total_tables = CafeTable.objects.filter(
        is_active=True
    ).count()

    available_tables = CafeTable.objects.filter(
        is_active=True,
        status="available"
    ).count()

    occupied_tables = CafeTable.objects.filter(
        is_active=True,
        status="occupied"
    ).count()

    cleaning_tables = CafeTable.objects.filter(
        is_active=True,
        status="cleaning"
    ).count()

    # THỐNG KÊ ĐƠN GỌI MÓN TẠI BÀN
    table_orders = Order.objects.filter(
        order_type="table"
    )

    pending_table_orders = table_orders.filter(
        status="pending"
    ).count()

    recent_table_orders = table_orders.select_related(
        "table",
        "user"
    ).prefetch_related(
        "items"
    ).order_by("-order_date")[:5]

    context = {
        "total_products": total_products,
        "total_categories": total_categories,
        "categories": categories,  # THÊM DÒNG NÀY
        "total_orders": total_orders,
        "total_customers": total_customers,
        "pending_orders": pending_orders,
        "completed_orders": completed_orders,
        "revenue": revenue,
        "recent_orders": recent_orders,
        "recent_products": recent_products,
        "low_stock_products": low_stock_products,
        "recent_customers": recent_customers,
        "total_tables": total_tables,
        "available_tables": available_tables,
        "occupied_tables": occupied_tables,
        "cleaning_tables": cleaning_tables,
        "pending_table_orders": pending_table_orders,
        "recent_table_orders": recent_table_orders,
    }

    return render(request, "dashboard/admin_dashboard.html", context)

@user_passes_test(is_admin, login_url="/login/")
def dashboard_products(request):

    keyword = request.GET.get("q", "").strip()

    products = Product.objects.select_related(
        "category"
    ).order_by("-created_at")

    if keyword:
        products = products.filter(
            Q(name__icontains=keyword) |
            Q(product_id__icontains=keyword) |
            Q(brand__icontains=keyword)
        )

    context = {
        "products": products,
        "keyword": keyword,
        "total_products": Product.objects.count(),
    }

    return render(
        request,
        "dashboard/sanpham.html",
        context
    )


# THÊM SẢN PHẨM
@user_passes_test(is_admin, login_url="/login/")
def dashboard_product_add(request):

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Thêm sản phẩm thành công!"
            )

            return redirect("dashboard_products")

        messages.error(
            request,
            "Thêm sản phẩm thất bại. Vui lòng kiểm tra lại!"
        )

    else:
        form = ProductForm()

    return render(
        request,
        "dashboard/product_form.html",
        {
            "form": form,
            "page_title": "Thêm sản phẩm",
            "button_text": "Thêm sản phẩm",
        }
    )


# SỬA SẢN PHẨM
@user_passes_test(is_admin, login_url="/login/")
def dashboard_product_edit(request, pk):

    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":

        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Cập nhật sản phẩm thành công!"
            )

            return redirect("dashboard_products")

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "dashboard/suasanpham.html",
        {
            "form": form,
            "product": product,
            "page_title": "Chỉnh sửa sản phẩm",
            "button_text": "Lưu thay đổi",
        }
    )


# XÓA SẢN PHẨM
@user_passes_test(is_admin, login_url="/login/")
@require_POST
def dashboard_product_delete(request, pk):

    product = get_object_or_404(Product, pk=pk)

    product_name = product.name

    product.delete()

    messages.success(
        request,
        f"Đã xóa sản phẩm {product_name}!"
    )

    return redirect("dashboard_products")

@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
def dashboard_tables(request):

    tables = CafeTable.objects.all()

    context = {
        "tables": tables,
        "total_tables": tables.count(),
        "available_tables": tables.filter(
            status="available"
        ).count(),
        "occupied_tables": tables.filter(
            status="occupied"
        ).count(),
        "cleaning_tables": tables.filter(
            status="cleaning"
        ).count(),
    }

    return render(
        request,
        "dashboard/tables.html",
        context
    )
@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
def dashboard_table_add(request):

    if request.method == "POST":

        table_number = request.POST.get(
            "table_number", ""
        ).strip()

        name = request.POST.get("name", "").strip()

        if not table_number:
            messages.error(request, "Vui lòng nhập mã bàn.")

        elif CafeTable.objects.filter(
            table_number=table_number
        ).exists():
            messages.error(request, "Mã bàn đã tồn tại.")

        else:
            CafeTable.objects.create(
                table_number=table_number,
                name=name
            )

            messages.success(
                request,
                "Thêm bàn thành công!"
            )

            return redirect("dashboard_tables")

    return render(
        request,
        "dashboard/dashboard_product_add.html"
    )

@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
def dashboard_table_qr(request, pk):

    table = get_object_or_404(
        CafeTable,
        pk=pk
    )

    menu_url = request.build_absolute_uri(
        reverse(
            "table_menu",
            kwargs={"token": table.qr_token}
        )
    )

    qr = qrcode.make(menu_url)

    buffer = BytesIO()

    qr.save(buffer, format="PNG")

    qr_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return render(
        request,
        "dashboard/table_qr.html",
        {
            "table": table,
            "qr_code": qr_base64,
            "menu_url": menu_url,
        }
    )

def table_menu(request, token):

    table = get_object_or_404(
        CafeTable,
        qr_token=token,
        is_active=True
    )

    # Khách quét QR: chuyển bàn trống thành có khách
    if table.status == "available":
        table.status = "occupied"
        table.save(update_fields=["status"])

    products = Product.objects.select_related(
        "category"
    ).order_by("name")

    categories = Category.objects.all()

    return render(
        request,
        "table_order/menu.html",
        {
            "table": table,
            "products": products,
            "categories": categories,
        }
    )


@require_POST
def table_checkout(request, token):

    table = get_object_or_404(
        CafeTable,
        qr_token=token,
        is_active=True
    )

    try:
        data = json.loads(request.body)

        items = data.get("items", [])
        note = data.get("note", "").strip()

        if not isinstance(items, list) or not items:
            return JsonResponse({
                "success": False,
                "message": "Vui lòng chọn món!"
            }, status=400)

        with transaction.atomic():

            table = CafeTable.objects.select_for_update().get(
                pk=table.pk,
                is_active=True
            )

            if table.status == "cleaning":
                return JsonResponse({
                    "success": False,
                    "message": "Bàn đang chờ dọn, chưa thể gọi món!"
                }, status=400)

            total_amount = Decimal("0")

            order = Order.objects.create(
                order_code="GC" + uuid.uuid4().hex[:8].upper(),
                user=(
                    request.user
                    if request.user.is_authenticated
                    else None
                ),
                table=table,
                order_type="table",
                total_amount=0,
                status="pending",
                note=note
            )

            for item in items:

                # Chấp nhận cả hai tên trường từ giao diện
                product_id = item.get("id") or item.get("product_id")

                quantity = int(item.get("quantity", 0))

                if not product_id or quantity <= 0:
                    raise ValueError(
                        "Thông tin sản phẩm hoặc số lượng không hợp lệ!"
                    )

                if quantity > 50:
                    raise ValueError("Số lượng món quá lớn!")

                product = Product.objects.get(pk=product_id)

                price = product.price
                subtotal = price * quantity
                total_amount += subtotal

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    quantity=quantity,
                    price=price
                )

            order.total_amount = total_amount
            order.save(update_fields=["total_amount"])

            # Khách đã gọi món thì bàn chắc chắn có người
            if table.status == "available":
                table.status = "occupied"
                table.save(update_fields=["status"])

        return JsonResponse({
            "success": True,
            "message": "Gửi đơn gọi món thành công!",
            "order_code": order.order_code,
            "total_amount": str(total_amount)
        })

    except (ValueError, TypeError, json.JSONDecodeError) as e:
        return JsonResponse({
            "success": False,
            "message": str(e)
        }, status=400)

    except Product.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": "Sản phẩm không tồn tại!"
        }, status=404)

    except Exception as e:
        return JsonResponse({
            "success": False,
            "message": "Đặt món thất bại: " + str(e)
        }, status=500)



@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
def dashboard_table_orders(request):

    orders = Order.objects.filter(
        order_type="table"
    ).select_related(
        "table",
        "user"
    ).prefetch_related(
        "items"
    ).order_by("-order_date")

    pending_count = orders.filter(
        status="pending"
    ).count()

    context = {
        "orders": orders,
        "pending_count": pending_count,
    }

    return render(
        request,
        "dashboard/table_orders.html",
        context
    )



@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
@require_POST
def dashboard_table_order_update(request, pk):

    new_status = request.POST.get("status")

    allowed_statuses = [
        "confirmed",
        "preparing",
        "served",
        "completed",
        "cancelled",
    ]

    if new_status not in allowed_statuses:
        messages.error(request, "Trạng thái không hợp lệ.")
        return redirect("dashboard_table_orders")

    with transaction.atomic():

        order = get_object_or_404(
            Order.objects.select_for_update().select_related("table"),
            pk=pk,
            order_type="table"
        )

        if order.status in ["completed", "cancelled"]:
            messages.error(request, "Đơn hàng đã kết thúc.")
            return redirect("dashboard_table_orders")

        order.status = new_status

        if new_status == "completed":
            order.is_paid = True

        order.save()

        # Khi hoàn tất đơn, kiểm tra các đơn khác của cùng bàn
        if new_status == "completed" and order.table:

            table = CafeTable.objects.select_for_update().get(
                pk=order.table.pk
            )

            # Kiểm tra còn đơn nào chưa hoàn thành của bàn không
            remaining_orders = Order.objects.filter(
                table=table,
                order_type="table"
            ).exclude(
                status__in=["completed", "cancelled"]
            )

            if not remaining_orders.exists():
                table.status = "available"
                table.save(update_fields=["status"])

    messages.success(
        request,
        "Cập nhật đơn hàng thành công!"
    )

    return redirect("dashboard_table_orders")


# XÓA ĐƠN GỌI MÓN
@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
@require_POST
def dashboard_table_order_delete(request, pk):

    with transaction.atomic():

        order = get_object_or_404(
            Order.objects.select_for_update().select_related("table"),
            pk=pk,
            order_type="table"
        )

        table = order.table
        order_code = order.order_code

        order.delete()

        # Nếu xóa đơn và bàn không còn đơn đang xử lý,
        # trả bàn về trạng thái trống
        if table:

            remaining_orders = Order.objects.filter(
                table=table,
                order_type="table"
            ).exclude(
                status__in=["completed", "cancelled"]
            )

            if not remaining_orders.exists():

                table = CafeTable.objects.select_for_update().get(
                    pk=table.pk
                )

                table.status = "available"
                table.save(update_fields=["status"])

    messages.success(
        request,
        f"Đã xóa đơn {order_code}!"
    )

    return redirect("dashboard_table_orders")



@require_POST
def dashboard_table_reset(request, pk):
    table = get_object_or_404(CafeTable, pk=pk)

    table.status = "available"
    table.save(update_fields=["status"])

    messages.success(
        request,
        f"Bàn {table.name} đã được reset về bàn trống."
    )

    return redirect("dashboard_tables")


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()

    if request.method == "POST":
        product.product_id = request.POST.get("product_id")
        product.name = request.POST.get("name")
        product.brand = request.POST.get("brand")
        product.price = request.POST.get("price")
        product.quantity = request.POST.get("quantity")
        product.description = request.POST.get("description")

        category_id = request.POST.get("category")
        product.category = get_object_or_404(Category, pk=category_id)

        if request.FILES.get("image"):
            product.image = request.FILES.get("image")

        product.save()

        messages.success(request, "Cập nhật sản phẩm thành công!")
        return redirect("dashboard_products")

    return render(
        request,
        "dashboard/sua_sanpham.html",
        {
            "product": product,
            "categories": categories,
        }
    )


@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
def dashboard_order_detail(request, pk):

    order = get_object_or_404(
        Order.objects.select_related(
            "user"
        ).prefetch_related(
            "items"
        ),
        pk=pk,
        order_type="online"
    )

    return render(
        request,
        "dashboard/hoadon.html",
        {
            "order": order,
            "items": order.items.all(),
        }
    )

@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
def online_orders(request):

    orders = Order.objects.filter(
        order_type="online"
    ).select_related(
        "user"
    ).prefetch_related(
        "items"
    ).order_by("-order_date")

    pending_count = orders.filter(
        status="pending"
    ).count()

    context = {
        "orders": orders,
        "pending_count": pending_count,
        "total_orders": orders.count(),
    }

    return render(
        request,
        "dashboard/donhang.html",
        context
    )


@login_required(login_url="login")
@user_passes_test(is_admin, login_url="/login/")
def order_detail(request, pk):

    order = get_object_or_404(
        Order.objects.select_related(
            "user"
        ).prefetch_related(
            "items"
        ),
        pk=pk,
        order_type="online"
    )

    return render(
        request,
        "dashboard/hoadon.html",
        {
            "order": order,
            "items": order.items.all(),
        }
    )