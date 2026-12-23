from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("booking.urls")),
    path("", lambda request: JsonResponse({"name": "HotelConnect AI API", "status": "ok"})),
]
