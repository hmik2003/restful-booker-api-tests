"""
Bugs these tests found in the API.

Each test describes the correct behaviour, so it fails today, and pytest reports it as "xfailed".
strict=True means the run turns red on the day a bug is fixed, so this list cannot go out of date.
"""

import pytest


def known_bug(number: int, what: str):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"BUG-{number:02} {what}")


@known_bug(1, "A wrong password answers 200 OK")
def test_a_wrong_password_answers_401(api):
    assert api.sign_in(username="admin", password="wrong").status_code == 401


@known_bug(2, "A missing required field crashes the server")
@pytest.mark.parametrize("field", ["firstname", "lastname", "totalprice", "depositpaid", "bookingdates"])
def test_a_missing_field_answers_400(api, new_booking, field):
    booking = new_booking()
    del booking[field]
    assert api.create(booking).status_code == 400


@known_bug(3, "A price that is not a number is saved as null")
def test_a_price_in_words_is_refused(api, new_booking):
    assert api.create(new_booking(totalprice="cheap")).status_code == 400


@known_bug(4, "The decimals of a price are lost")
def test_a_price_keeps_its_decimals(api, new_booking):
    assert api.create(new_booking(totalprice=111.99)).json()["booking"]["totalprice"] == 111.99


@known_bug(5, "A negative price is accepted")
def test_a_negative_price_is_refused(api, new_booking):
    assert api.create(new_booking(totalprice=-50)).status_code == 400


@known_bug(6, "A guest can check out before checking in")
def test_checkout_before_checkin_is_refused(api, new_booking):
    dates = {"checkin": "2027-03-14", "checkout": "2027-03-10"}
    assert api.create(new_booking(bookingdates=dates)).status_code == 400


@known_bug(7, "An invalid date is saved as 0NaN-aN-aN")
def test_an_invalid_date_is_refused(api, new_booking):
    dates = {"checkin": "not-a-date", "checkout": "2027-03-10"}
    assert api.create(new_booking(bookingdates=dates)).status_code == 400


@known_bug(8, "An XML answer says it is HTML")
def test_xml_has_the_right_content_type(api, saved):
    response = api.read(saved[0], headers={"Accept": "application/xml"})
    assert "xml" in response.headers["Content-Type"]


@known_bug(9, "Changing a booking that does not exist answers 405")
@pytest.mark.parametrize("action", ["replace", "delete"])
def test_changing_a_missing_booking_answers_404(api, admin, new_booking, action):
    data = [new_booking()] if action == "replace" else []
    assert getattr(api, action)(99_999_999, *data, **admin).status_code == 404


@known_bug(10, "Deleting answers 201 Created")
def test_deleting_answers_200_or_204(api, admin, new_booking):
    booking_id = api.create(new_booking()).json()["bookingid"]
    assert api.delete(booking_id, **admin).status_code in (200, 204)


@known_bug(11, "Searching by check-in date skips bookings on that exact day")
def test_search_includes_the_exact_checkin_day(api, saved):
    booking_id, booking = saved
    found = api.find(lastname=booking["lastname"], checkin="2027-03-10").json()
    assert found == [{"bookingid": booking_id}]
