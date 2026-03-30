# Location — Travel Destination Recommender

A Django web application that detects the user's geographic location and returns curated travel destination recommendations based on their region.

## Features

- Browser-based geolocation (via the Web Geolocation API)
- Reverse geocoding using the OpenStreetMap Nominatim API
- Region-based travel recommendations (Americas, Europe, Asia, Oceania)
- Device type detection from User-Agent
- All location data saved to a database with timestamp
- Interactive travel gallery UI with destination cards and map markers

## Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Backend   | Python, Django 6.0.3, Django REST Framework |
| Frontend  | HTML5, Vanilla CSS3, Vanilla JavaScript |
| Database  | SQLite3                             |
| Geocoding | OpenStreetMap Nominatim API         |
| Images    | Unsplash                            |

## Project Structure

```
Location/
├── manage.py
├── db.sqlite3
├── root/                   # Django project configuration
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── location/               # Main application
    ├── models.py           # Location model
    ├── views.py            # Home view + Location API
    ├── serializers.py      # DRF input/output serializers
    ├── urls.py             # URL routing
    ├── admin.py            # Django admin configuration
    ├── migrations/         # Database migrations
    └── templates/
        └── location/
            └── home.html   # Frontend UI
```

## API

### `POST /location/`

Accepts coordinates, reverse-geocodes them, saves the location, and returns travel recommendations.

**Request body:**
```json
{
  "latitude": 48.8566,
  "longitude": 2.3522
}
```

**Response:**
```json
{
  "latitude": 48.8566,
  "longitude": 2.3522,
  "address": "Paris, Île-de-France, France",
  "device": "Other (desktop)",
  "user_agent": "Mozilla/5.0 ...",
  "recommendations": {
    "top": [...],
    "must_visit": [...],
    "inspiration": [...],
    "markers": [...]
  }
}
```

## Getting Started

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd Location

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install django djangorestframework requests user-agents

# Apply migrations
python manage.py migrate

# Start the development server
python manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

## How It Works

1. User opens the homepage and clicks **"Find My Location"**
2. The browser requests GPS coordinates via the Geolocation API
3. Coordinates are sent to `POST /location/`
4. The backend calls OpenStreetMap Nominatim to resolve the address
5. The backend detects the user's device from the `User-Agent` header
6. The backend determines the region by longitude:
   - `lon < -30` → Americas
   - `-30 ≤ lon < 60` → Europe
   - `60 ≤ lon < 160` → Asia
   - `lon ≥ 160` → Oceania
7. Location data is saved to the database
8. The frontend renders destination cards and a map with markers

## Database Model

```python
class Location(models.Model):
    latitude    # DecimalField
    longitude   # DecimalField
    address     # TextField (resolved via Nominatim)
    user_agent  # TextField
    device      # CharField (e.g. "iPhone (mobile)")
    created_at  # DateTimeField (auto)
```

## Admin

Access the Django admin panel at `/admin/` to browse and search saved locations.
