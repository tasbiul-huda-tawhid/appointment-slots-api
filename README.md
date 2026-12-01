# Appointment Slots API

**[Try the demo](https://tasbiul-huda-tawhid.github.io/appointment-slots-api/)** · [Run it locally with the live API](#run-it-locally)

This small Python project gives other apps a list of appointment times. It doesn’t book appointments. All seven times are fictional.

Click **Get all 7** to see what an old app gets in one request. Click **Get 3 at a time**, then **Next page**, to see what a new app gets: three times, three more, then the last one.

## Why make two versions?

Imagine a front desk has an app that expects the full list of appointments. If the server starts sending only the first three, that app might show the wrong schedule even though the request succeeded. The project adds a new route for smaller pages and leaves the old route alone. That lets new apps load less data up front without making old apps change.

The online demo uses saved responses from the Python API. The local demo calls the real Python server with each click.

## Run it locally

You need Python 3.9 or newer. No extra packages.

```sh
python3 api.py
```

Open [http://127.0.0.1:8000/demo](http://127.0.0.1:8000/demo) in your browser. Press Ctrl+C in the terminal to stop the server.

| Request | What comes back |
| --- | --- |
| `GET /slots` | All seven slots in one JSON list. |
| `GET /v2/slots?limit=3&offset=0` | The first three slots and the starting point for the next page. |

Each slot has an ID and a UTC start time. The new route returns `items` and `next_offset`. No next page is shown when `next_offset` is null. The default page size is 3; invalid parameters return a JSON error.

## Run the tests

```sh
python3 -m unittest discover -s tests -v
```

The tests check all seven legacy slots and reconstruct that same list from the three new pages. If the old app receives just three slots, the test fails even when the server returns HTTP 200.

This is a standalone, AI-assisted portfolio demo. It uses static sample data, with no accounts, database, real bookings, or deployed Python backend.
