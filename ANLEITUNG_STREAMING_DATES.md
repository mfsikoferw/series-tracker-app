# Anleitung: Release-Daten für Streaming-Dienste anpassen

## Problem
TMDB zeigt oft US-Ausstrahlungstermine, aber in Deutschland können Streaming-Dienste (WOW, Netflix, Prime, etc.) andere Release-Termine haben.

## Lösung: 2 Möglichkeiten

### Option 1: Automatische Anpassung (Einfach)
Das Tool `adjust_episodes.py` verschiebt alle Episoden einer Serie um X Tage:

```bash
python adjust_episodes.py
```

**Workflow:**
1. Serie in der App hinzufügen (bekommt automatisch TMDB-Daten)
2. Tool starten
3. Serie auswählen
4. Anzahl der Tage eingeben (z.B. `+1` für einen Tag später)
5. Bestätigen

**Beispiel:**
```
Serie ID: 1
Tage verschieben (+/- Zahl): +1
```
→ Alle Episoden werden um 1 Tag nach vorne verschoben

### Option 2: Präzise Anpassung (Für komplexe Fälle)
Erstelle ein eigenes Python-Skript für exakte Termine:

```python
import database

database.init_db()

# Serie finden
series = database.get_all_series()
my_series = [s for s in series if 'SERIENNAME' in s['title'].upper()][0]

# Exakte Termine setzen
episodes_schedule = [
    (1, 1, '2026-01-16'),  # Staffel, Episode, Datum
    (1, 2, '2026-01-16'),
    (1, 3, '2026-01-23'),
    # ... weitere Episoden
]

for season, episode, air_date in episodes_schedule:
    database.update_episode_date(
        series_id=my_series['id'],
        season_number=season,
        episode_number=episode,
        new_air_date=air_date
    )
```

Speichere als z.B. `fix_meine_serie.py` und führe aus:
```bash
python fix_meine_serie.py
```

## Beispiel: PONIES auf WOW Germany
```bash
python fix_ponies_dates.py
```

Dies setzt die korrekten WOW Germany Termine:
- 16.01.2026: Episode 1 & 2
- 23.01.2026: Episode 3 & 4
- 30.01.2026: Episode 5 & 6
- 06.02.2026: Episode 7 & 8

## Nach der Anpassung
1. Browser aktualisieren (F5)
2. Die Episoden erscheinen nun an den korrekten Tagen im Kalender

## Tipp: Release-Termine recherchieren
Für deutsche Streaming-Release-Termine:
- WOW: https://www.wowerkunden.de/serien
- Netflix: In der Netflix-App > Serie > "Weitere Episoden"
- Prime Video: In der App bei der Serie nachsehen
- TV-Sendetermine: https://www.fernsehserien.de
