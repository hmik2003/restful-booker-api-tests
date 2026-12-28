import schemas
from fastjsonschema import validate


def ids(response) -> list[int]:
    assert response.status_code == 200
    validate(schemas.BOOKING_IDS, response.json())
    return [row["bookingid"] for row in response.json()]


def test_the_full_list_contains_a_new_booking(api, saved):
    assert saved[0] in ids(api.find())


def test_search_by_last_name_finds_one_booking(api, saved):
    booking_id, booking = saved
    assert ids(api.find(lastname=booking["lastname"])) == [booking_id]


def test_first_and_last_name_must_both_match(api, saved):
    booking_id, booking = saved
    assert ids(api.find(firstname="Ayesha", lastname=booking["lastname"])) == [booking_id]
    assert ids(api.find(firstname="Someone", lastname=booking["lastname"])) == []


def test_an_unknown_name_gives_an_empty_list(api):
    assert ids(api.find(lastname="nobody-has-this-name")) == []


def test_search_text_is_never_run_as_a_query(api):
    assert ids(api.find(lastname="' OR '1'='1")) == []


def test_search_by_dates(api, saved):
    booking_id, booking = saved
    name = booking["lastname"]
    assert ids(api.find(lastname=name, checkin="2027-03-09")) == [booking_id]
    assert ids(api.find(lastname=name, checkin="2027-03-11")) == []
    assert ids(api.find(lastname=name, checkout="2027-03-15")) == [booking_id]
    assert ids(api.find(lastname=name, checkout="2027-03-13")) == []
