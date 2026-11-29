# Kathmandu Rayzrs FC — Official Website

Premium production-ready Flask application for **Kathmandu Rayzrs Football Club** (The Yoddhas).

Transformed from the Jhapa FC base project with full rebrand, updated design system, accurate club identity, and preserved feature set.

## Club Identity
- **Official Name:** Kathmandu Rayzrs Football Club
- **Nickname:** The Yoddhas
- **Location:** Kathmandu, Nepal
- **Home Stadium:** Dasharath Rangasala
- **Competition:** Nepal Super League (NSL)
- **Hashtag:** #RajdhaniKoSaan
- **Founded:** 2021 · Inaugural NSL Champions

## Brand Colours
| Role | Hex |
|------|-----|
| Rayzrs Red | `#E51D35` |
| Royal Blue | `#173B91` |
| Midnight | `#080D19` |
| Dark Navy | `#111D35` |
| Gold Accent | `#D9B65D` |
| Muted Text | `#A8B2C5` |

Typography: **Bebas Neue** (headings) · **Inter** (body) · **Rajdhani** (stats/numbers)

## Features
- Cinematic homepage with club crest, match centre, league table, news, squad highlights
- First-team squad & individual player profiles (admin-managed)
- Coaching staff / leadership
- Fixtures, results, match reports, league standings
- News & announcements
- Photo gallery
- Legends & club museum
- Official merchandise store + shopping cart + checkout
- Custom jersey designer
- Fan membership registration + digital membership cards
- Fan photo frame generator
- Contact & enquiry system
- AI chatbot (Rayzri) using live site data
- Sponsors & partners
- Complete admin CMS with authentication & optional 2FA
- Cloudinary image storage (required on Vercel)
- SEO metadata, Open Graph, robots.txt

## Tech Stack
- Python Flask + SQLAlchemy + Flask-Login + Flask-Migrate
- PostgreSQL (Neon recommended) / SQLite for local
- HTML5 / CSS3 / Vanilla JS
- Vercel-compatible (`api/index.py` + `vercel.json`)

## Setup (Local)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env — set SECRET_KEY, DATABASE_URL (optional for SQLite), Cloudinary keys

python app.py
```

Open http://localhost:5000

### Admin
- URL: `/admin/login`
- Default email: `admin@kathmandurayzrs.com`
- Default password: `admin123` (change immediately)

## Production / Vercel
See `DEPLOY.md`. Required environment variables are listed in `.env.example`.

Key points:
- Use Neon (or similar) PostgreSQL via `DATABASE_URL`
- Configure Cloudinary — local filesystem is ephemeral on Vercel
- Set a strong `SECRET_KEY` and change `ADMIN_PASSWORD`
- `SEED_ON_START=true` seeds demo content once; set `false` after first deploy

## Content Policy
- No fabricated players, results, or sponsors.
- Squad, leadership, matches, news and products are fully manageable via admin.
- Official crest is included under `static/images/logo.png` (Wikipedia fair-use logo). Replace via admin Site Settings when official high-resolution assets are supplied.
- Placeholder content is clearly marked and replaceable.

## Unavailable Real-World Content (requires official club data)
- Current full squad list with verified photos & stats
- Coaching staff photographs and detailed bios
- Live / upcoming fixture list for the current season
- Official merchandise product photography
- Confirmed current sponsors / kit partner assets
- High-resolution official crest and brand guidelines beyond public logo

Upload these through the admin panel when available.

## Project Structure
```
app.py              # Application factory & entry
config.py           # Configuration
models/             # SQLAlchemy models
routes/             # main, shop, admin blueprints
services/seed.py    # Demo + accurate club seed data
templates/          # Jinja2 public + admin templates
static/             # CSS, JS, images, uploads
api/index.py        # Vercel serverless entry
vercel.json         # Vercel routing
```

Website designed & developed as a full digital platform for Kathmandu Rayzrs FC.
