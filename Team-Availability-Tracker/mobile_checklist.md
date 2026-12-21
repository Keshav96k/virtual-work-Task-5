# Phone checklist

- The page has <meta name="viewport" content="width=device-width, initial-scale=1"> (the starter does).
- The grid uses repeat(auto-fill, minmax(min(100%, 220px), 1fr)): one column on a phone, more on wider screens.
- Toggles and buttons are at least 44 x 44 px so a thumb can hit them.
- Long names wrap (overflow-wrap: anywhere) instead of widening the page: there is no sideways scrolling.
- Text is at least 16 px.

## Test it
1. DevTools (F12) > the phone icon (Toggle device toolbar, Ctrl+Shift+M).
2. Try 360 x 800 and 390 x 844, then a tablet width.
3. Open it on your real phone: run the app with app.run(host="0.0.0.0") on your home Wi-Fi and open
   http://<your computer's IP>:5000 on the phone. Switch back to the default afterwards.
4. Take the phone screenshot for the README.
