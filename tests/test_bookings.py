"""Create, read, change and delete."""

import pytest
import schemas
from fastjsonschema import validate


def test_the_api_is_up(api):
    assert api.ping().ok


def test_a_new_booking_is_returned_as_it_was_sent(api, new_booking):
    booking = new_booking()
    response = api.create(booking)
    assert response.status_code == 200
    validate(schemas.CREATED, response.json())
    assert response.json()["booking"] == booking


def test_a_new_booking_can_be_read_back(api, saved):
    booking_id, booking = saved
    response = api.read(booking_id)
    assert response.status_code == 200
    validate(schemas.BOOKING, response.json())
    assert response.json() == booking


def test_two_equal_bookings_get_different_numbers(api, new_booking):
    booking = new_booking()
    first, second = api.create(booking).json(), api.create(booking).json()
    assert first["bookingid"] != second["bookingid"]


@pytest.mark.parametrize(
    "changes",
    [
        {"totalprice": 0},
        {"totalprice": 999_999},
        {"depositpaid": False},
        {"firstname": "Zoë", "additionalneeds": "صبح کا ناشتہ"},
        {"firstname": 'O\'Brien <b>&"quoted"</b>'},
        {"firstname": "A" * 500},
        {"bookingdates": {"checkin": "2028-02-29", "checkout": "2028-03-01"}},
    ],
    ids=["free", "very expensive", "no deposit", "other alphabets", "special characters", "long name", "leap day"],
)
def test_unusual_but_valid_values_are_saved_unchanged(api, new_booking, changes):
    booking = new_booking(**changes)
    booking_id = api.create(booking).json()["bookingid"]
    assert api.read(booking_id).json() == booking


def test_additional_needs_are_optional(api, new_booking):
    booking = new_booking()
    del booking["additionalneeds"]
    response = api.create(booking)
    assert response.status_code == 200
    assert response.json()["booking"] == booking


def test_put_replaces_the_whole_booking(api, admin, saved, new_booking):
    booking_id, _ = saved
    replacement = new_booking(firstname="Bilal", totalprice=90, depositpaid=False)
    response = api.replace(booking_id, replacement, **admin)
    assert response.status_code == 200
    assert response.json() == replacement
    assert api.read(booking_id).json() == replacement


def test_patch_changes_only_the_given_fields(api, admin, saved):
    booking_id, booking = saved
    response = api.change(booking_id, {"totalprice": 310}, **admin)
    assert response.status_code == 200
    assert api.read(booking_id).json() == booking | {"totalprice": 310}


def test_repeating_a_put_changes_nothing(api, admin, saved, new_booking):
    booking_id, _ = saved
    replacement = new_booking()
    first = api.replace(booking_id, replacement, **admin)
    second = api.replace(booking_id, replacement, **admin)
    assert first.json() == second.json() == api.read(booking_id).json()


def test_a_deleted_booking_is_gone(api, admin, new_booking):
    booking = new_booking()
    booking_id = api.create(booking).json()["bookingid"]
    assert api.delete(booking_id, **admin).ok
    assert api.read(booking_id).status_code == 404
    assert api.find(lastname=booking["lastname"]).json() == []


@pytest.mark.parametrize("booking_id", [99_999_999, 0, -1, "abc"])
def test_a_booking_that_does_not_exist_gives_404(api, booking_id):
    assert api.read(booking_id).status_code == 404


def test_broken_json_is_refused(api):
    response = api.request("POST", "/booking", data='{"firstname": ', headers={"Content-Type": "application/json"})
    assert response.status_code == 400
