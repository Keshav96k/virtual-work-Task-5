# API contract: Team Availability Tracker

## GET /members
    200 OK
    [{"id": 1, "name": "...", "role": "Project lead", "available": true}, ...]

`available` is a real JSON boolean (true / false), not 1 / 0 and not "true".

## PATCH /members/<id>
Body (JSON): `{"available": false}`

| Situation | Status | Body |
|---|---|---|
| Saved | 200 | the updated member `{"id": 3, "name": "...", "role": "...", "available": false}` |
| Body not JSON, not an object, or available missing | 400 | `{"error": "Send {\"available\": true} or false."}` |
| available is not a boolean ("yes", 1, null) | 400 | same as above |
| No member with that id | 404 | `{"error": "No member with id 99."}` |

The page changes a card only after a 200 reply, using the value in the reply.
