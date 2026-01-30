# Beispiel: Shrinking (Apple TV+ Deutschland)

## Workflow zum Hinzufügen von Shrinking

### 1. Serie in der App hinzufügen
1. Öffne http://127.0.0.1:5000
2. Suche nach "Shrinking"
3. Klicke auf die Serie um sie hinzuzufügen
4. Die Serie wird mit TMDB-Daten (meist US-Termine) hinzugefügt

### 2. Release-Daten für Apple TV+ Deutschland anpassen

**Methode 1: Interaktives Tool (Empfohlen)**

```bash
python set_streaming_dates.py
```

Dann:
- Serie wählen: Shrinking (z.B. ID: 2)
- Streaming-Dienst: 2 (Apple TV+)
- Release-Muster: 2 (1 Episode pro Woche)
- Startdatum: 2026-01-28 (Staffel 3 Start - Mittwochs)

**Methode 2: Automatisches Skript**

Erstelle eine Datei `fix_shrinking_appletv.py`:

```python
import database

database.init_db()

# Shrinking finden
series = database.get_all_series()
shrinking = [s for s in series if 'SHRINKING' in s['title'].upper()]

if shrinking:
    series_id = shrinking[0]['id']

    # Apple TV+ Deutschland Release-Schema
    # 1 Episode pro Woche ab 28.01.2026 (Mittwoch)
    episodes_schedule = [
        (3, 1, '2026-01-28'),  # Staffel 3, Episode 1
        (3, 2, '2026-02-04'),  # 1 Woche später
        (3, 3, '2026-02-11'),
        (3, 4, '2026-02-18'),
        (3, 5, '2026-02-25'),
        (3, 6, '2026-03-04'),
        (3, 7, '2026-03-11'),
        (3, 8, '2026-03-18'),
        (3, 9, '2026-03-25'),
        (3, 10, '2026-04-01'),
    ]

    for season, episode, air_date in episodes_schedule:
        database.update_episode_date(
            series_id=series_id,
            season_number=season,
            episode_number=episode,
            new_air_date=air_date
        )

    print(f"[OK] Shrinking auf Apple TV+ Deutschland Termine angepasst!")
```

Dann ausführen:
```bash
python fix_shrinking_appletv.py
```

### 3. Browser aktualisieren
- Drücke F5 im Browser
- Die Episoden erscheinen nun an den Apple TV+ Deutschland Terminen im Kalender

## Wichtig: Echte Release-Termine recherchieren

Apple TV+ Deutschland-Termine findest du:
- In der Apple TV+ App (iOS/Mac/TV)
- Auf der Apple TV+ Website nach Login
- Bei Serienstarts oft auf https://www.fernsehserien.de

**Typisches Apple TV+ Release-Schema:**
- Neue Serien: Oft 2-3 Episoden zum Start, dann 1/Woche
- Staffelstarts: Variiert je nach Serie
- Tag: Meist Dienstag oder Mittwoch in Deutschland (kann variieren)

**Shrinking Staffel 3:**
- Start: 28.01.2026 (Mittwoch)
- Dann wöchentlich: 04.02., 11.02., 18.02., usw. (jeden Mittwoch)
