# DineFlow Restaurant — Multi-page Flask Website

A responsive Flask + MongoDB restaurant website with separate Home, About, Menu, Gallery, and Contact pages, plus a reservation chatbot.

## Pages
- `/` — Home page with hero, highlights and featured dishes
- `/about` — Restaurant story, values and ambience
- `/menu` — 70+ sample menu items, category filters and live search
- `/gallery` — Restaurant, food and dining photos
- `/contact` — Phone, email, customer support, address and hours

## Setup on Windows
1. Install Python 3.10+ and MongoDB Community Server.
2. Open this project folder in VS Code.
3. Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and set a private `FLASK_SECRET_KEY` and valid MongoDB URI.
6. Replace the sample phone numbers, email, address and hours with your real business details in `.env`.
7. Start the app:
   ```powershell
   python app.py
   ```
8. Open http://127.0.0.1:5000

## Notes
- Menu prices and contact details are sample content. Verify and update them before publishing.
- Restaurant photos are loaded from Unsplash, so an internet connection is needed to display them.
- The chatbot stores reservations in MongoDB. Start MongoDB before testing booking, lookup or cancellation.
- The app checks slot capacity at 20 guests per date/time; adjust this rule in `app.py` to match your venue.
