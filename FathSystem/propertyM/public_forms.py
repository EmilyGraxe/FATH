from django import forms
from django.utils import timezone

from .models import HotelBooking, HotelRoom, PublicListing


class PropertySearchForm(forms.Form):
    PURPOSE_CHOICES = [("", "Rent or buy"), *PublicListing.PURPOSE_CHOICES]
    TYPE_CHOICES = [("", "Any property type"), *PublicListing.TYPE_CHOICES]
    SORT_CHOICES = [
        ("recommended", "Recommended"),
        ("price_asc", "Price: low to high"),
        ("price_desc", "Price: high to low"),
        ("newest", "Newest"),
    ]

    q = forms.CharField(
        required=False,
        max_length=100,
        label="What are you looking for?",
        widget=forms.SearchInput(
            attrs={
                "autocomplete": "off",
                "data-suggestions": "/search-suggestions/",
            }
        ),
    )
    purpose = forms.ChoiceField(required=False, choices=PURPOSE_CHOICES)
    property_type = forms.ChoiceField(required=False, choices=TYPE_CHOICES)
    region = forms.CharField(required=False, max_length=100)
    district = forms.CharField(required=False, max_length=100)
    min_price = forms.DecimalField(required=False, min_value=0, decimal_places=0)
    max_price = forms.DecimalField(required=False, min_value=0, decimal_places=0)
    bedrooms = forms.IntegerField(required=False, min_value=0, max_value=30)
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES, initial="recommended")

    def clean(self):
        cleaned_data = super().clean()
        minimum = cleaned_data.get("min_price")
        maximum = cleaned_data.get("max_price")
        if minimum is not None and maximum is not None and minimum > maximum:
            self.add_error("max_price", "Maximum price must be at least the minimum.")
        return cleaned_data


class StaySearchForm(forms.Form):
    q = forms.CharField(required=False, max_length=100, label="Where are you going?")
    check_in = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    check_out = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    guests = forms.IntegerField(required=False, min_value=1, max_value=30, initial=1)

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get("check_in")
        check_out = cleaned_data.get("check_out")
        if bool(check_in) != bool(check_out):
            self.add_error("check_out", "Enter both check-in and check-out dates.")
        if check_in and check_in < timezone.localdate():
            self.add_error("check_in", "Check-in must be today or later.")
        if check_in and check_out and check_out <= check_in:
            self.add_error("check_out", "Check-out must be after check-in.")
        return cleaned_data


class HotelBookingForm(forms.Form):
    guest_name = forms.CharField(max_length=120, label="Your name")
    phone_number = forms.CharField(max_length=30, label="Phone number")
    email = forms.EmailField(required=False)
    check_in = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    check_out = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    guest_count = forms.IntegerField(min_value=1, max_value=30, initial=1)

    def __init__(self, *args, room: HotelRoom, **kwargs):
        self.room = room
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get("check_in")
        check_out = cleaned_data.get("check_out")
        guest_count = cleaned_data.get("guest_count")

        if check_in and check_in < timezone.localdate():
            self.add_error("check_in", "Check-in must be today or later.")
        if bool(check_in) != bool(check_out):
            self.add_error("check_out", "Enter both check-in and check-out dates.")
        if check_in and check_out and check_out <= check_in:
            self.add_error("check_out", "Check-out must be after check-in.")
        if guest_count and guest_count > self.room.max_guests:
            self.add_error(
                "guest_count",
                f"This room accommodates up to {self.room.max_guests} guests.",
            )
        if check_in and check_out and check_out > check_in:
            conflict = HotelBooking.objects.filter(
                room=self.room,
                status__in=HotelBooking.BLOCKING_STATUSES,
                check_in__lt=check_out,
                check_out__gt=check_in,
            ).exists()
            if conflict:
                self.add_error(
                    "check_in",
                    "This room already has a request or booking for those dates.",
                )
        return cleaned_data
