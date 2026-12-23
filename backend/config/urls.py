from django.urls import path, include
from django.http import JsonResponse, HttpResponseRedirect

def administration_redirect(request):
    return HttpResponseRedirect("https://hotelconnect-ai-web.onrender.com/administration")

urlpatterns = [
    path("admin/", administration_redirect),
    path("api/", include("booking.urls")),
    path("", lambda request: JsonResponse({"name": "HotelConnect AI API", "status": "ok"})),
]
