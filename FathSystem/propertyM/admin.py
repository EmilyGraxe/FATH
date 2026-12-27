from django.contrib import admin
from .models import Hotel, HotelBooking, HotelRoom, PublicListing


@admin.register(PublicListing)
class PublicListingAdmin(admin.ModelAdmin):
    list_display = (
        "title", "purpose", "property_type", "district", "price_ugx",
        "status", "is_available",
    )
    list_filter = ("status", "purpose", "property_type", "is_available", "region")
    search_fields = ("title", "region", "district", "locality")


class HotelRoomInline(admin.TabularInline):
    model = HotelRoom
    extra = 0


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "region", "status")
    list_filter = ("status", "region")
    search_fields = ("name", "region", "district", "locality")
    inlines = (HotelRoomInline,)


@admin.register(HotelRoom)
class HotelRoomAdmin(admin.ModelAdmin):
    list_display = ("name", "hotel", "nightly_price_ugx", "max_guests", "is_active")
    list_filter = ("is_active", "hotel__region")
    search_fields = ("name", "hotel__name", "hotel__district")


@admin.register(HotelBooking)
class HotelBookingAdmin(admin.ModelAdmin):
    list_display = (
        "guest_name", "room", "check_in", "check_out", "guest_count",
        "status", "requested_at",
    )
    list_filter = ("status", "check_in", "requested_at")
    search_fields = ("guest_name", "phone_number", "email", "room__hotel__name")
    readonly_fields = ("requested_at",)
