"""The API can also speak XML."""

from xml.etree import ElementTree


def test_a_booking_can_be_read_as_xml(api, saved):
    booking_id, booking = saved
    response = api.read(booking_id, headers={"Accept": "application/xml"})
    assert response.status_code == 200
    root = ElementTree.fromstring(response.content)
    assert root.tag == "booking"
    assert root.findtext("lastname") == booking["lastname"]
    assert root.findtext("bookingdates/checkin") == "2027-03-10"


def test_a_booking_can_be_created_with_xml(api, admin):
    xml = """<booking><firstname>Bilal</firstname><lastname>Ahmed</lastname><totalprice>75</totalprice>
      <depositpaid>true</depositpaid><bookingdates><checkin>2027-05-01</checkin><checkout>2027-05-02</checkout></bookingdates>
      <additionalneeds>Late arrival</additionalneeds></booking>"""
    response = api.request("POST", "/booking", data=xml, headers={"Content-Type": "text/xml"})
    assert response.status_code == 200
    booking_id = response.json()["bookingid"]
    assert api.read(booking_id).json()["additionalneeds"] == "Late arrival"
    api.delete(booking_id, **admin)


def test_an_unknown_format_is_refused(api, saved):
    assert not api.read(saved[0], headers={"Accept": "text/plain"}).ok
