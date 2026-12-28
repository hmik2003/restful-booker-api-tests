"""The shape every answer must have. A missing, renamed or extra field fails the test."""

DATE = {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}

BOOKING = {
    "type": "object",
    "required": ["firstname", "lastname", "totalprice", "depositpaid", "bookingdates"],
    "additionalProperties": False,
    "properties": {
        "firstname": {"type": "string"},
        "lastname": {"type": "string"},
        "totalprice": {"type": "integer"},
        "depositpaid": {"type": "boolean"},
        "bookingdates": {
            "type": "object",
            "required": ["checkin", "checkout"],
            "additionalProperties": False,
            "properties": {"checkin": DATE, "checkout": DATE},
        },
        "additionalneeds": {"type": "string"},
    },
}

CREATED = {
    "type": "object",
    "required": ["bookingid", "booking"],
    "additionalProperties": False,
    "properties": {"bookingid": {"type": "integer"}, "booking": BOOKING},
}

BOOKING_IDS = {
    "type": "array",
    "items": {
        "type": "object",
        "required": ["bookingid"],
        "additionalProperties": False,
        "properties": {"bookingid": {"type": "integer"}},
    },
}

TOKEN = {
    "type": "object",
    "required": ["token"],
    "additionalProperties": False,
    "properties": {"token": {"type": "string", "minLength": 10}},
}
