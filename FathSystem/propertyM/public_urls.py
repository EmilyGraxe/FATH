from django.urls import path

from . import public_views

urlpatterns = [
    path("", public_views.marketplace_home, name="homepage"),
    path("properties/", public_views.property_search, name="property-search"),
    path("properties/<int:pk>/", public_views.property_detail, name="property-detail"),
    path("search-suggestions/", public_views.search_suggestions, name="search-suggestions"),
    path("stays/", public_views.stay_search, name="stay-search"),
    path("stays/<int:pk>/", public_views.stay_detail, name="stay-detail"),
    path("stays/rooms/<int:room_id>/request/", public_views.booking_request, name="booking-request"),
    path("booking-received/", public_views.booking_received, name="booking-received"),
]
