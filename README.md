# Hotel Vyhlídka – rezervační systém

Ročníkový projekt v Djangu – jednoduchá webová aplikace pro hotelové rezervace.

## O projektu

Aplikace umožňuje:
- prohlížet seznam hotelových pokojů včetně fotografií
- zobrazit detail každého pokoje (parametry, popis, dostupné služby, obsazenost)
- spravovat data přes administrační rozhraní Djanga (pokoje, hosty, služby, rezervace)

## Datový model

Aplikace `rezervace` obsahuje 6 propojených modelů:

| Model | Popis | Klíčové vazby |
| --- | --- | --- |
| `Customer` | Hosté hotelu | — |
| `Room` | Hotelové pokoje (číslo, typ, kapacita, cena, fotka) | — |
| `Service` | Doplňkové služby (snídaně, wellness, parkování…) | — |
| `PaymentMethod` | Platební metody (karta, hotovost, převod) | — |
| `Reservation` | Konkrétní rezervace | FK → Customer, Room, PaymentMethod; M:N → Service |
| `ReservationService` | Mezitabulka rezervace ↔ služba s množstvím | FK → Reservation, Service |

## Stránky

- `/` – úvodní stránka s přehledem hotelu
- `/pokoje/` – seznam všech pokojů
- `/pokoje/<id>/` – detail pokoje + nabídka služeb + jeho rezervace
- `/admin/` – administrace (login: `student`)

## Spuštění

```bash
# 1. vytvořit a aktivovat venv
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # Linux/Mac

# 2. nainstalovat závislosti
pip install -r requirements.txt

# 3. spustit migrace (databáze db.sqlite3 je součástí repa včetně ukázkových dat)
python manage.py migrate

# 4. spustit dev server
python manage.py runserver
```

Aplikace běží na `http://127.0.0.1:8000/`.

## Použité technologie

- Python 3.13
- Django 6.0
- Pillow (pro `ImageField`)
- SQLite3 (vývojová databáze)
- Bootstrap 5 (z CDN)

## Struktura projektu

```
DjangoProject/
├── djangoproject/        # konfigurace projektu (settings, urls, wsgi)
├── rezervace/            # aplikace
│   ├── migrations/
│   ├── templates/rezervace/  # base.html + 3 stránky
│   ├── admin.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── media/rooms/          # nahrané fotky pokojů
├── db.sqlite3            # SQLite DB s ukázkovými daty
├── manage.py
├── requirements.txt
└── README.md
```
