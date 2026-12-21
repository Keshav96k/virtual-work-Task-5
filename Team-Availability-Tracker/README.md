# Team Availability Tracker

A responsive team dashboard for viewing eight sample team members and changing each person's availability. The Flask API saves changes in SQLite, and the page updates the card and availability count only after the server confirms the save.

## Features

- Eight fictional sample members loaded from `members.json` the first time the app starts.
- Flask REST API with `GET /members` and `PATCH /members/<id>`.
- SQLite persistence in `team.db` (created automatically).
- Strict validation: `available` must be a JSON boolean (`true` or `false`).
- Clear `400` and `404` API responses.
- A pending state disables the switch and dims its card while the save is in progress.
- Failed or offline saves keep the previous saved state and show an error message.
- Responsive card grid and large switch controls for phone screens.

## Built with

Python 3.10+, Flask, SQLite, HTML5, CSS3 and JavaScript Fetch API.

## Project structure

```text
Team-Availability-Tracker/
├── app.py                 # Flask application and API routes
├── members.json           # Eight fictional sample members
├── team.db                # Created automatically on first run
├── requirements.txt       # Python dependencies
├── check_members.py       # Provided API verification script
├── api_contract.md        # API routes, request and response rules
├── failure_testing.md    # Deliberate save-failure test steps
├── mobile_checklist.md   # Phone and responsive-layout checklist
├── confirmed_update.png  # Save-flow diagram supplied with the task
└── static/
    ├── index.html
    ├── app.js
    └── style.css
```

## Run on Windows 11 (PowerShell)

Open VS Code in the `Team-Availability-Tracker` folder. Open Terminal and run:

```powershell
python --version
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. Keep the terminal running while you use the app.

If PowerShell blocks environment activation, you can skip activation and use the venv Python directly:

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Then open **http://127.0.0.1:5000**.

## UI previews

These desktop and phone previews show the completed interface with the eight sample members. They were rendered against a small mocked API response for the screenshot, not against a live Flask server. Start the app and run the API checker below to verify the real backend on your computer.

![Desktop UI preview](desktop-preview.png)

![Phone UI preview](mobile-preview.png)

## API

| Method | Path | Request | Success | Purpose |
|---|---|---|---|---|
| GET | `/members` | None | `200` JSON list | Returns every member, ordered by name. |
| PATCH | `/members/<id>` | `{"available": true}` | `200` updated member | Saves one member's availability. |

Error responses:

| Status | When it is returned |
|---|---|
| `400` | Invalid JSON, body is not an object, `available` is missing, or its value is not a boolean. |
| `404` | The member ID does not exist. |
| `500` | Save-failure simulation is enabled with `FAIL_PATCH=1`. |

The `available` field in API replies is a real JSON boolean, not the number `0`/`1` or a string.

## Verify the API

1. Start the app in the first terminal with `python app.py`.
2. Open a second terminal in this same project folder.
3. Run:

```powershell
python check_members.py
```

The checker reads the list, changes the first member, verifies the saved state, checks invalid request bodies and an unknown ID, then restores the member's original value. A successful run should finish with **0 failed**. Optional: for a server on another port, use `python check_members.py --base http://127.0.0.1:5001`.

## Test failure handling

Follow `failure_testing.md` to test `FAIL_PATCH=1`, browser DevTools Offline mode and Slow 3G. After each failure test, refresh the page and confirm the displayed values match the database.

## Check the phone layout

Follow `mobile_checklist.md`. In Chrome DevTools, open the device toolbar (`Ctrl+Shift+M`) and test 360 × 800, 390 × 844 and a tablet width. The grid collapses to one column on narrow screens; member names wrap instead of causing horizontal scrolling.

## Save-flow diagram

The supplied `confirmed_update.png` shows the required sequence: the control is disabled while the PATCH is pending; on `200`, the card and count use the saved response; on an error or no reply, the previous state is restored and an error is shown.

## What I learned

- How to create Flask API routes and return JSON with suitable HTTP status codes.
- How to store application data in SQLite and convert SQLite values to JSON booleans.
- How to validate API request bodies before updating the database.
- How to use JavaScript `fetch()` and handle HTTP errors and network failures.
- Why the interface should display only server-confirmed availability states.
- How to design a responsive CSS Grid layout and test touch controls on smaller screens.

## Credits

- Starter files, sample team members, API contract, checker, save-flow diagram, failure guide and mobile checklist: VirtualWorks Task 5 materials supplied with this exercise.
- No external images or icon libraries are used.
- Fetch API reference: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API
- CSS Grid reference: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout
