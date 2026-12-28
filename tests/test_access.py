"""Reading is open to everybody. Changing a booking needs the admin."""

import pytest
import schemas
from client import ADMIN
from fastjsonschema import validate


def test_the_admin_gets_a_token(api):
    response = api.sign_in(**ADMIN)
    assert response.status_code == 200
    validate(schemas.TOKEN, response.json())


@pytest.mark.parametrize(
    "credentials",
    [
        {"username": "admin", "password": "wrong"},
        {"username": "ADMIN", "password": "password123"},
        {"username": "admin"},
        {},
    ],
    ids=["wrong password", "username in capitals", "no password", "nothing"],
)
def test_wrong_details_give_no_token(api, credentials):
    assert "token" not in api.sign_in(**credentials).json()


@pytest.mark.parametrize(
    "caller",
    [{}, {"headers": {"Cookie": "token=made-up"}}, {"auth": ("admin", "wrong")}],
    ids=["nobody", "made-up token", "wrong basic password"],
)
@pytest.mark.parametrize("action", ["replace", "change", "delete"])
def test_only_the_admin_can_change_a_booking(api, saved, new_booking, action, caller):
    booking_id, booking = saved
    data = {"replace": [new_booking()], "change": [{"totalprice": 1}], "delete": []}[action]
    response = getattr(api, action)(booking_id, *data, **caller)
    assert response.status_code == 403
    assert api.read(booking_id).json() == booking, "The booking changed although the request was refused"


def test_basic_authentication_works_too(api, saved):
    booking_id, _ = saved
    response = api.change(booking_id, {"firstname": "Bilal"}, auth=(ADMIN["username"], ADMIN["password"]))
    assert response.status_code == 200
    assert response.json()["firstname"] == "Bilal"
