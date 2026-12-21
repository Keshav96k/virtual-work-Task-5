# Testing failures on purpose

The page must never show a state that was not saved. Test all three ways:

## 1. FAIL_PATCH=1 (built into the starter)
    PowerShell:     $env:FAIL_PATCH = "1"; .venv\Scripts\python app.py
    macOS / Linux:  FAIL_PATCH=1 .venv/bin/python app.py
Every PATCH now answers 500. Click a toggle: it must switch back and show an error message, and the count must
not change. Start the server again without FAIL_PATCH for normal use (in PowerShell: Remove-Item Env:FAIL_PATCH).

## 2. DevTools offline
Open DevTools (F12) > Network > change "No throttling" to "Offline". Click a toggle: the fetch fails without
any reply (status 0 in the api() helper): the same switch-back and message must happen.

## 3. Slow network
Network > "Slow 3G" (or "3G"). Click a toggle: it should be disabled and the card dimmed until the reply
arrives, so a second click cannot send a second request.

## Also check
- Refresh the page after each test: the cards show what the database holds.
- The count at the top always equals the number of green cards.
