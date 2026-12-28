"""A thin client for the booking API, so tests read like sentences and URLs live in one place."""

import os

import requests

BASE_URL = os.environ.get("BASE_URL", "http://localhost:3001")
ADMIN = {"username": "admin", "password": "password123"}  # published in the API's own documentation


class BookingApi:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/json"

    def request(self, method: str, path: str, **options) -> requests.Response:
        return self.session.request(method, self.base_url + path, timeout=15, **options)

    def ping(self):
        return self.request("GET", "/ping")

    def sign_in(self, **credentials):
        return self.request("POST", "/auth", json=credentials)

    def find(self, **filters):
        return self.request("GET", "/booking", params=filters)

    def read(self, booking_id, **options):
        return self.request("GET", f"/booking/{booking_id}", **options)

    def create(self, booking: dict):
        return self.request("POST", "/booking", json=booking)

    def replace(self, booking_id, booking: dict, **options):
        return self.request("PUT", f"/booking/{booking_id}", json=booking, **options)

    def change(self, booking_id, fields: dict, **options):
        return self.request("PATCH", f"/booking/{booking_id}", json=fields, **options)

    def delete(self, booking_id, **options):
        return self.request("DELETE", f"/booking/{booking_id}", **options)
