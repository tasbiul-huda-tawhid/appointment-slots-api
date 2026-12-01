# Appointment Slots API: adding pagination without breaking clients

This is a small, AI-assisted portfolio demo with seven fictional appointments. It is not a booking system, a production service, or a submission of coursework.

## Why keep two routes?

Existing clients expect a JSON array containing all slots. Returning the first three records with a successful HTTP status would quietly break them. The legacy route deliberately keeps its original shape and order. A separate, opt-in route adds pagination.

| Route | Contract |
| --- | --- |
| `GET /slots` | All seven slots in a JSON array, in order. |
| `GET /v2/slots?limit=3&offset=0` | An object with `items` and `next_offset`. Follow offsets 0, 3, and 6 for page sizes 3, 3, and 1. The final offset is null. |

A slot contains `id` and `starts_at` (an ISO 8601 UTC timestamp). The v2 route defaults to limit 3 and offset 0. It accepts a limit from 1 to 50 and an offset from 0 to the end of the list. An offset exactly at the end returns an empty page; invalid, repeated, or unknown parameters return a JSON 400 error.

## Run it

Use Python 3.9 or newer. No additional packages are required.

```sh
python3 api.py
```

In another terminal:

```sh
curl http://127.0.0.1:8000/slots
curl 'http://127.0.0.1:8000/v2/slots?limit=3&offset=0'
curl 'http://127.0.0.1:8000/v2/slots?limit=3&offset=3'
curl 'http://127.0.0.1:8000/v2/slots?limit=3&offset=6'
```

Stop the server with Ctrl+C.

## Run the contract tests

```sh
python3 -m unittest discover -s tests -v
```

The tests start a real local HTTP server. They check the original array shape and exact ID order, reconstruct the legacy response from all three new pages, and cover invalid parameters and the end of the list. The legacy assertion fails if a server returns HTTP 200 with only one page.

## Deliberate limits

Data is static and in memory. There is no authentication, persistence, live appointment data or deployment. Offset pagination is sufficient for this fixed dataset; a changing dataset would warrant a stable ordering key and a separate decision about cursor pagination.
