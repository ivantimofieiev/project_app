from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Listing, Booking

class ListingTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="alex", password="Test1234")
        self.client.login(username="alex", password="Test1234")

    def test_create_listing(self):
        """Проверяем создание нового объявления"""
        data = {
            "title": "Gemütliche Wohnung in Berlin",
            "description": "2 Zimmer, Balkon, nahe Zentrum",
            "city": "Berlin",
            "district": "Mitte",
            "price": 850.00,
            "rooms": 2,
            "housing_type": "apartment"
        }
        response = self.client.post("/api/listings/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Listing.objects.count(), 1)
        self.assertEqual(Listing.objects.get().title, "Gemütliche Wohnung in Berlin")

    def test_edit_listing(self):
        """Проверяем редактирование объявления"""
        listing = Listing.objects.create(
            owner=self.user,
            title="Kleine Wohnung",
            description="Altbau",
            city="Hamburg",
            price=500,
            rooms=1,
            housing_type="apartment"
        )
        url = f"/api/listings/{listing.id}/"
        response = self.client.patch(url, {"price": 600}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        listing.refresh_from_db()
        self.assertEqual(listing.price, 600)

class BookingTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(username="owner", password="Pass1234")
        self.renter = User.objects.create_user(username="renter", password="Pass1234")
        self.listing = Listing.objects.create(
            owner=self.owner,
            title="Haus in München",
            description="Großes Haus mit Garten",
            city="München",
            price=1500,
            rooms=4,
            housing_type="house"
        )
        self.client.login(username="renter", password="Pass1234")

    def test_create_booking(self):
        """Проверяем создание бронирования"""
        data = {
            "listing": self.listing.id,
            "start_date": "2025-11-10",
            "end_date": "2025-11-15"
        }
        response = self.client.post("/api/bookings/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Booking.objects.count(), 1)
        booking = Booking.objects.get()
        self.assertEqual(booking.renter, self.renter)
        self.assertEqual(booking.listing, self.listing)
        self.assertEqual(booking.status, "pending")
