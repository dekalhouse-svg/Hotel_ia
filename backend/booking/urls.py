from django.urls import path
from .views import HotelList, HotelDetail, BookingList, RoomAvailability, CreateBooking, CancelBooking, ReviewList, FavoriteList, MyPayments, Dashboard, GuidedAssistant, AuthCheck, MyNotifications, ProfileUpdate, RegisterAccount, AssistantMemoryView
from .admin_api import AdminOverview, AdminHotels, AdminBookings, AdminUsers, AdminRooms

urlpatterns = [
    path("auth/register/", RegisterAccount.as_view()),
    path("auth/check/", AuthCheck.as_view()),
    path("profile/", ProfileUpdate.as_view()),
    path("hotels/", HotelList.as_view()),
    path("hotels/<slug:slug>/", HotelDetail.as_view()),
    path("hotels/<int:hotel_id>/reviews/", ReviewList.as_view()),
    path("bookings/", BookingList.as_view()),
    path("rooms/availability/", RoomAvailability.as_view()),
    path("bookings/create/", CreateBooking.as_view()),
    path("bookings/<int:pk>/cancel/", CancelBooking.as_view()),
    path("favorites/", FavoriteList.as_view()),
    path("notifications/", MyNotifications.as_view()),
    path("owner/bookings/<int:booking_id>/payments/", MyPayments.as_view()),
    path("dashboard/", Dashboard.as_view()),
    path("assistant/", GuidedAssistant.as_view()),
    path("assistant/memory/", AssistantMemoryView.as_view()),
    path("admin/overview/", AdminOverview.as_view()),
    path("admin/hotels/", AdminHotels.as_view()),
    path("admin/bookings/", AdminBookings.as_view()),
    path("admin/users/", AdminUsers.as_view()),
    path("admin/rooms/", AdminRooms.as_view()),
]
