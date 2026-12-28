# API and load tests for Restful Booker

[![Tests](https://github.com/hmik2003/restful-booker-api-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/hmik2003/restful-booker-api-tests/actions/workflows/tests.yml)
[![Results](https://img.shields.io/endpoint?url=https://hmik2003.github.io/restful-booker-api-tests/badge.json)](https://hmik2003.github.io/restful-booker-api-tests/api/)
![Pytest](https://img.shields.io/badge/Pytest-9-0A9EDC?logo=pytest&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-Newman-FF6C37?logo=postman&logoColor=white)
![JMeter](https://img.shields.io/badge/JMeter-5.6-D22128?logo=apachejmeter&logoColor=white)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[Restful Booker](https://github.com/mwinteringham/restful-booker) is a hotel booking API made for testers to practise on, with bugs left in on purpose. This repository tests it in three ways: Pytest for the details, Postman for one booking from start to finish, and JMeter for speed under load.

**[Open the latest reports](https://hmik2003.github.io/restful-booker-api-tests/)** · [See the runs](https://github.com/hmik2003/restful-booker-api-tests/actions/workflows/tests.yml)

## Bugs found

Each bug has a test that describes the correct behaviour. The test is marked as a known bug, and the run turns red on the day the bug is fixed, so this list stays true.

| Bug | What happens | What should happen |
| --- | --- | --- |
| 1 | Signing in with a wrong password answers `200 OK` | `401` |
| 2 | A booking without a required field crashes the server with `500` | `400` |
| 3 | The price `"cheap"` is saved as `null` | `400` |
| 4 | The price `111.99` is saved as `111` | Keep the decimals |
| 5 | The price `-50` is accepted | `400` |
| 6 | A guest can check out before checking in | `400` |
| 7 | The date `not-a-date` is saved as `0NaN-aN-aN` | `400` |
| 8 | An XML answer has the content type `text/html` | `application/xml` |
| 9 | Changing a booking that does not exist answers `405` | `404` |
| 10 | Deleting a booking answers `201 Created` | `200` or `204` |
| 11 | A search by check-in date skips bookings on that exact day | Include them |

The tests are in [test_known_bugs.py](tests/test_known_bugs.py).

## What is tested

| File | What it checks |
| --- | --- |
| [test_bookings.py](tests/test_bookings.py) | Create, read, replace, change and delete, plus unusual but valid values |
| [test_search.py](tests/test_search.py) | Search by name and dates, and searches that should find nothing |
| [test_access.py](tests/test_access.py) | Who may change a booking, and that a refused request changes nothing |
| [test_formats.py](tests/test_formats.py) | Reading and creating bookings in XML |
| [schemas.py](tests/schemas.py) | The exact shape of every answer |
| [Postman collection](postman/restful-booker.postman_collection.json) | Eight requests that follow one booking, ready to import in Postman |
| [JMeter plan](jmeter/booking-load.jmx) | 25 users who create, read and search bookings for 40 seconds |

The load test fails when 5% of the answers take longer than 300 ms, or when more than 1% of the requests go wrong. [check_load.py](scripts/check_load.py) holds the limits.

## Run it

Start the API with Docker, then run the tests:

```bash
docker run -d -p 3001:3001 mwinteringham/restfulbooker

pip install -r requirements.txt
pytest

npx newman run postman/restful-booker.postman_collection.json
jmeter -n -t jmeter/booking-load.jmx -l results.jtl && python scripts/check_load.py results.jtl
```

Without Docker, the functional tests can use the public copy of the API: `BASE_URL=https://restful-booker.herokuapp.com pytest`. Please never point the load test at it, because other people practise there too.

## CI

[The workflow](.github/workflows/tests.yml) runs on every push and pull request, and every day at 08:20 in Islamabad. Each of the three jobs starts its own copy of the API in Docker, so they cannot disturb each other.
