from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Hotel, HotelBooking, HotelRoom, PublicListing
from .public_forms import HotelBookingForm, PropertySearchForm, StaySearchForm


def _published_listings():
    return PublicListing.objects.filter(
        status="published", is_available=True
    ).select_related("building", "unit")


def _pagination_urls(request, page):
    urls = {}
    if page.has_previous():
        params = request.GET.copy()
        params["page"] = page.previous_page_number()
        urls["previous_url"] = f"?{params.urlencode()}"
    if page.has_next():
        params = request.GET.copy()
        params["page"] = page.next_page_number()
        urls["next_url"] = f"?{params.urlencode()}"
    return urls


def marketplace_home(request):
    listings = _published_listings()[:6]
    stays = (
        Hotel.objects.filter(status="published", rooms__is_active=True)
        .distinct()
        .prefetch_related("rooms")[:3]
    )
    return render(
        request,
        "marketplace/home.html",
        {"featured_listings": listings, "featured_stays": stays},
    )


def property_search(request):
    form = PropertySearchForm(request.GET or None)
    listings = _published_listings()
    if form.is_valid():
        filters = form.cleaned_data
        query = filters.get("q")
        if query:
            listings = listings.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(region__icontains=query)
                | Q(district__icontains=query)
                | Q(locality__icontains=query)
            )
        for field in ("purpose", "property_type", "region", "district"):
            value = filters.get(field)
            if value:
                key = f"{field}__iexact" if field in ("region", "district") else field
                listings = listings.filter(**{key: value})
        if filters.get("min_price") is not None:
            listings = listings.filter(price_ugx__gte=filters["min_price"])
        if filters.get("max_price") is not None:
            listings = listings.filter(price_ugx__lte=filters["max_price"])
        if filters.get("bedrooms") is not None:
            listings = listings.filter(bedrooms__gte=filters["bedrooms"])

        ordering = {
            "price_asc": ("price_ugx",),
            "price_desc": ("-price_ugx",),
            "newest": ("-published_at", "-created_at"),
            "recommended": ("-published_at", "-created_at"),
        }
        listings = listings.order_by(*ordering[filters.get("sort") or "recommended"])

    page = Paginator(listings, 12).get_page(request.GET.get("page"))
    return render(
        request,
        "marketplace/property_search.html",
        {
            "form": form,
            "page": page,
            "listings": page.object_list,
            **_pagination_urls(request, page),
        },
    )


def property_detail(request, pk):
    listing = get_object_or_404(_published_listings(), pk=pk)
    return render(request, "marketplace/property_detail.html", {"listing": listing})


def search_suggestions(request):
    query = request.GET.get("q", "").strip()[:100]
    if len(query) < 2:
        return JsonResponse({"suggestions": []})
    matches = _published_listings().filter(
        Q(title__icontains=query)
        | Q(region__icontains=query)
        | Q(district__icontains=query)
        | Q(locality__icontains=query)
    ).values_list("title", "locality", "district", "region")[:30]
    suggestions = []
    seen = set()
    for row in matches:
        for value in row:
            candidate = (value or "").strip()
            if candidate and query.casefold() in candidate.casefold():
                normalized = candidate.casefold()
                if normalized not in seen:
                    seen.add(normalized)
                    suggestions.append(candidate)
                    if len(suggestions) == 8:
                        return JsonResponse({"suggestions": suggestions})
    return JsonResponse({"suggestions": suggestions})


def stay_search(request):
    form = StaySearchForm(request.GET or None)
    hotels = Hotel.objects.filter(status="published").distinct()
    rooms = HotelRoom.objects.filter(is_active=True, hotel__status="published")
    if form.is_valid():
        filters = form.cleaned_data
        query = filters.get("q")
        if query:
            hotels = hotels.filter(
                Q(name__icontains=query)
                | Q(description__icontains=query)
                | Q(region__icontains=query)
                | Q(district__icontains=query)
                | Q(locality__icontains=query)
            )
        guests = filters.get("guests")
        if guests:
            rooms = rooms.filter(max_guests__gte=guests)
        check_in = filters.get("check_in")
        check_out = filters.get("check_out")
        if check_in and check_out and check_out > check_in:
            unavailable = HotelBooking.objects.filter(
                room__in=rooms,
                status__in=HotelBooking.BLOCKING_STATUSES,
                check_in__lt=check_out,
                check_out__gt=check_in,
            ).values("room__hotel_id")
            hotels = hotels.exclude(pk__in=unavailable)
        hotels = hotels.filter(rooms__in=rooms)
    hotels = hotels.prefetch_related("rooms").order_by("name")
    page = Paginator(hotels, 12).get_page(request.GET.get("page"))
    return render(
        request,
        "marketplace/stay_search.html",
        {
            "form": form,
            "page": page,
            "hotels": page.object_list,
            **_pagination_urls(request, page),
        },
    )


def stay_detail(request, pk):
    hotel = get_object_or_404(
        Hotel.objects.filter(status="published").prefetch_related("rooms"),
        pk=pk,
    )
    rooms = hotel.rooms.filter(is_active=True)
    return render(
        request,
        "marketplace/stay_detail.html",
        {"hotel": hotel, "rooms": rooms},
    )


def booking_request(request, room_id):
    room = get_object_or_404(
        HotelRoom.objects.select_related("hotel").filter(
            is_active=True, hotel__status="published"
        ),
        pk=room_id,
    )
    form = HotelBookingForm(request.POST or None, room=room)
    if request.method == "POST" and form.is_valid():
        booking = HotelBooking(
            room=room,
            guest_name=form.cleaned_data["guest_name"],
            phone_number=form.cleaned_data["phone_number"],
            email=form.cleaned_data["email"],
            check_in=form.cleaned_data["check_in"],
            check_out=form.cleaned_data["check_out"],
            guest_count=form.cleaned_data["guest_count"],
        )
        try:
            with transaction.atomic():
                booking.full_clean()
                booking.save()
        except ValidationError as error:
            for field, errors in error.message_dict.items():
                for message in errors:
                    form.add_error(field if field in form.fields else None, message)
        else:
            messages.success(
                request,
                "Your booking request was received. The property will confirm availability.",
            )
            return redirect("booking-received")
    return render(
        request,
        "marketplace/booking_request.html",
        {"form": form, "room": room},
    )


def booking_received(request):
    return render(request, "marketplace/booking_received.html")
