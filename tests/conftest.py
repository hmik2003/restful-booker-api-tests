import uuid

import pytest
from client import ADMIN, BookingApi


@pytest.fixture(scope="session")
def api():
    return BookingApi()


@pytest.fixture(scope="session")
def admin(api):
    """The header that proves the caller may change bookings."""
    token = api.sign_in(**ADMIN).json()["token"]
    return {"headers": {"Cookie": f"token={token}"}}


@pytest.fixture
def new_booking():
    """Valid data for a booking. The last name is unique, so a search finds this booking and no other."""

    def build(**changes) -> dict:
        booking = {
            "firstname": "Ayesha",
            "lastname": f"Khan-{uuid.uuid4().hex[:10]}",
            "totalprice": 240,
            "depositpaid": True,
            "bookingdates": {"checkin": "2027-03-10", "checkout": "2027-03-14"},
            "additionalneeds": "Breakfast",
        }
        return booking | changes

    return build


@pytest.fixture
def saved(api, admin, new_booking):
    """A booking that exists on the server. It is deleted again after the test."""
    booking = new_booking()
    booking_id = api.create(booking).json()["bookingid"]
    yield booking_id, booking
    api.delete(booking_id, **admin)
