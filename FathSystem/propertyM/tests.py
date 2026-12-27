from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Building, Hotel, HotelBooking, HotelRoom, PublicListing


class PublicMarketplaceTests(TestCase):
    def setUp(self):
        self.available = PublicListing.objects.create(
            title="Family home near town",
            purpose="rent",
            property_type="house",
            region="Central",
            district="Kampala",
            locality="Ntinda",
            price_ugx=750000,
            price_period="month",
            bedrooms=3,
            status="published",
        )
        self.draft = PublicListing.objects.create(
            title="Private draft house",
            purpose="sale",
            property_type="house",
            region="Central",
            district="Kampala",
            price_ugx=90000000,
            status="draft",
        )
        self.unavailable = PublicListing.objects.create(
            title="Rented property",
            purpose="rent",
            property_type="apartment",
            region="Central",
            district="Wakiso",
            price_ugx=500000,
            status="published",
            is_available=False,
        )

    def test_public_home_and_search_exclude_unpublished_inventory(self):
        home = self.client.get(reverse("homepage"))
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "Find a place to call yours.")
        self.assertNotContains(home, "staff/console")
        self.assertNotContains(home, "Tenant")

        response = self.client.get(
            reverse("property-search"),
            {"purpose": "rent", "district": "Kampala", "max_price": "800000"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["listings"]),
            [self.available],
        )

    def test_search_suggestions_only_use_public_available_listings(self):
        response = self.client.get(
            reverse("search-suggestions"), {"q": "Kamp"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Kampala", response.json()["suggestions"])
        self.assertNotIn("Private draft house", response.json()["suggestions"])

    def test_invalid_search_budget_is_not_applied(self):
        response = self.client.get(
            reverse("property-search"),
            {"min_price": "800000", "max_price": "100000"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(response.context["page"].paginator.count, 1)

    def test_public_detail_does_not_expose_unavailable_or_draft_listings(self):
        draft_response = self.client.get(
            reverse("property-detail", args=[self.draft.pk])
        )
        unavailable_response = self.client.get(
            reverse("property-detail", args=[self.unavailable.pk])
        )
        self.assertEqual(draft_response.status_code, 404)
        self.assertEqual(unavailable_response.status_code, 404)

    def test_public_detail_hides_related_internal_management_fields(self):
        building = Building.objects.create(
            use_type="Residential",
            description="Apartment",
            building_name="Internal building record",
            owner="Private owner",
            commission=12,
            notes="Staff-only notes",
        )
        self.available.building = building
        self.available.save()

        response = self.client.get(
            reverse("property-detail", args=[self.available.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Private owner")
        self.assertNotContains(response, "Staff-only notes")
        self.assertNotContains(response, "Internal building record")

class StaffAccessTests(TestCase):
    def test_anonymous_users_cannot_access_management_or_json_endpoints(self):
        protected_urls = [
            reverse("dashboard"),
            reverse("dashboard1"),
            reverse("calender"),
            reverse("propertyM:buildings"),
            reverse("propertyM:unitsList"),
            reverse("propertyM:get_unit"),
            reverse("propertyM:get_blocks"),
        ]
        for url in protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn("/staff/sign-in/", response["Location"])

        self.assertEqual(self.client.get("/admin/").status_code, 404)

        admin_response = self.client.get("/staff/console/", follow=True)
        self.assertEqual(admin_response.status_code, 200)
        self.assertContains(admin_response, "Sign in to continue.")
        self.assertNotContains(admin_response, "Django administration")

    def test_authenticated_non_staff_users_are_still_blocked(self):
        user = get_user_model().objects.create_user(
            username="member", password="safe-test-password"
        )
        self.client.force_login(user)
        response = self.client.get(reverse("propertyM:buildings"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/staff/sign-in/", response["Location"])

    def test_non_staff_credentials_cannot_use_the_staff_sign_in(self):
        get_user_model().objects.create_user(
            username="member", password="safe-test-password"
        )
        response = self.client.post(
            reverse("staff-login"),
            {"username": "member", "password": "safe-test-password"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_staff_can_access_existing_backoffice_views(self):
        staff = get_user_model().objects.create_user(
            username="operator", password="safe-test-password", is_staff=True
        )
        self.client.force_login(staff)
        self.assertEqual(self.client.get(reverse("propertyM:buildings")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)


class HotelBookingTests(TestCase):
    def setUp(self):
        self.hotel = Hotel.objects.create(
            name="Lake View Stay",
            region="Western",
            district="Kasese",
            locality="Kilembe",
            status="published",
        )
        self.room = HotelRoom.objects.create(
            hotel=self.hotel,
            name="Family room",
            max_guests=3,
            nightly_price_ugx=180000,
        )
        self.check_in = timezone.localdate() + timedelta(days=5)
        self.check_out = self.check_in + timedelta(days=2)

    def booking_data(self, **overrides):
        data = {
            "guest_name": "Amina Guest",
            "phone_number": "+256700000000",
            "email": "amina@example.test",
            "check_in": self.check_in.isoformat(),
            "check_out": self.check_out.isoformat(),
            "guest_count": "2",
        }
        data.update(overrides)
        return data

    def test_guest_can_submit_a_booking_request_without_an_account(self):
        response = self.client.post(
            reverse("booking-request", args=[self.room.pk]),
            self.booking_data(),
        )
        self.assertRedirects(response, reverse("booking-received"))
        booking = HotelBooking.objects.get()
        self.assertEqual(booking.status, "requested")
        self.assertEqual(booking.room, self.room)

    def test_booking_request_rejects_dates_capacity_and_existing_requests(self):
        existing = HotelBooking.objects.create(
            room=self.room,
            guest_name="Existing Guest",
            phone_number="+256700000001",
            check_in=self.check_in,
            check_out=self.check_out,
            guest_count=1,
        )
        same_dates = self.client.post(
            reverse("booking-request", args=[self.room.pk]),
            self.booking_data(),
        )
        too_many_guests = self.client.post(
            reverse("booking-request", args=[self.room.pk]),
            self.booking_data(guest_count="4", check_in=(self.check_out + timedelta(days=1)).isoformat(), check_out=(self.check_out + timedelta(days=2)).isoformat()),
        )
        invalid_dates = self.client.post(
            reverse("booking-request", args=[self.room.pk]),
            self.booking_data(check_in=self.check_out.isoformat(), check_out=self.check_in.isoformat()),
        )

        self.assertEqual(same_dates.status_code, 200)
        self.assertEqual(too_many_guests.status_code, 200)
        self.assertEqual(invalid_dates.status_code, 200)
        self.assertEqual(HotelBooking.objects.count(), 1)
        self.assertEqual(HotelBooking.objects.get(), existing)

    def test_stay_search_hides_rooms_with_conflicting_requests(self):
        HotelBooking.objects.create(
            room=self.room,
            guest_name="Existing Guest",
            phone_number="+256700000001",
            check_in=self.check_in,
            check_out=self.check_out,
            guest_count=1,
        )
        response = self.client.get(
            reverse("stay-search"),
            {
                "q": "Kilembe",
                "check_in": self.check_in.isoformat(),
                "check_out": self.check_out.isoformat(),
                "guests": "2",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page"].paginator.count, 0)

    def test_stay_detail_only_shows_active_rooms(self):
        HotelRoom.objects.create(
            hotel=self.hotel,
            name="Staff-only room",
            max_guests=2,
            nightly_price_ugx=100000,
            is_active=False,
        )
        response = self.client.get(reverse("stay-detail", args=[self.hotel.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Family room")
        self.assertNotContains(response, "Staff-only room")
