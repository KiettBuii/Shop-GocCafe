from django.shortcuts import redirect
from django.conf import settings


class LoginRequiredMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        allowed_paths = [
            "/login/",
            "/register/",
        ]

        # Cho phép static và media
        if request.path.startswith(("/static/", "/media/")):
            return self.get_response(request)

        # Cho phép Login và Register
        if request.path in allowed_paths:
            return self.get_response(request)

        # Nếu chưa đăng nhập thì chuyển đến Login
        if not request.user.is_authenticated:
            return redirect(
                f"{settings.LOGIN_URL}?next={request.path}"
            )

        return self.get_response(request)