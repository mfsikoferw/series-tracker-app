# Serien-Tracker mit Kalender

Eine lokale Webanwendung zum Tracken von TV-Serien und deren kommenden Episoden mit integrierter Kalenderansicht.

## Features

- **Serien-Suche**: Suche nach Serien über die TMDB-API
- **Automatische Episode-Erkennung**: Lädt automatisch alle kommenden Episoden
- **Intelligente wöchentliche Berechnung**: Wenn TMDB nur ein Startdatum hat, werden wöchentliche Releases automatisch berechnet
- **Kalender-Ansicht**: Visualisiert Release-Termine mit Serien-Covern
- **Lokale Speicherung**: Alle Daten werden lokal in einer SQLite-Datenbank gespeichert
- **Aktualisierungen**: Manuelles oder automatisches Aktualisieren der Episode-Daten

## Installation

### Voraussetzungen

- Python 3.8 oder höher
- pip (Python Package Manager)

### Setup

1. **Abhängigkeiten installieren**
   ```bash
   pip install -r requirements.txt
   ```

2. **Datenbank initialisieren**
   ```bash
   python database.py
   ```

3. **API-Key prüfen**
   Die `.env` Datei enthält bereits den TMDB API-Key. Bei Bedarf kann dieser angepasst werden.

## Anwendung starten

1. **Server starten**
   ```bash
   python app.py
   ```

2. **Browser öffnen**
   Öffne deinen Browser und navigiere zu:
   ```
   http://127.0.0.1:5000
   ```

## Verwendung

### Serien hinzufügen

1. Gib den Titel einer Serie in das Suchfeld ein
2. Klicke auf "Suchen"
3. Wähle die gewünschte Serie aus den Suchergebnissen
4. Die Serie wird hinzugefügt und alle kommenden Episoden werden automatisch geladen

### Serien verwalten

- **Aktualisieren**: Klicke auf "Aktualisieren" um die neuesten Episode-Daten zu laden
- **Löschen**: Klicke auf "Löschen" um eine Serie zu entfernen

### Kalender verwenden

- Navigiere mit den Pfeilen zwischen Monaten
- Hovere über Cover-Bilder um Episode-Details zu sehen
- Cover-Bilder zeigen welche Serien an welchem Tag neue Episoden bekommen

### ⚠️ WICHTIG: Zeitverschiebung USA → Deutschland

**TMDB zeigt US-Release-Termine!** Wegen der Zeitverschiebung erscheinen Serien in Deutschland meist **einen Tag später**.

**Nach dem Hinzufügen einer US-Serie IMMER ausführen:**

```bash
python shift_to_germany.py
```

**Beispiele:**
- Shrinking (Apple TV+): US Montag → Deutschland Dienstag
- Knight of the Seven Kingdoms (WOW): US Sonntag → Deutschland Montag

**Betrifft:** Apple TV+, WOW/HBO, Paramount+, Disney+ (US-Premieres)

Siehe `WICHTIG_ZEITVERSCHIEBUNG.md` und `QUICK_START.md` für Details.

---

### Alternative: Release-Daten manuell setzen

```bash
python set_streaming_dates.py
```

Das interaktive Tool für komplexere Anpassungen:
1. Serie auswählen
2. Streaming-Dienst wählen (WOW, Apple TV+, Netflix, Prime, Disney+)
3. Release-Muster (1/Woche, 2/Woche, Binge-Release, etc.)
4. Startdatum eingeben

## Automatische Aktualisierung

Um Episode-Daten automatisch zu aktualisieren, kann das `auto_update.py` Script verwendet werden:

```bash
python auto_update.py
```

### Windows Task Scheduler (empfohlen)

1. Öffne den Task Scheduler
2. Erstelle eine neue Aufgabe
3. Trigger: Täglich um z.B. 6:00 Uhr
4. Aktion: `python.exe` mit dem Pfad zu `auto_update.py` als Argument

### Linux/Mac (cron)

Füge folgende Zeile zu deiner crontab hinzu:
```bash
0 6 * * * /usr/bin/python3 /pfad/zum/projekt/auto_update.py
```

## Projektstruktur

```
serienkalender/
├── app.py                 # Flask-Anwendung (Hauptserver)
├── database.py            # Datenbank-Funktionen
├── tmdb_api.py           # TMDB API-Integration
├── auto_update.py        # Automatisches Update-Script
├── requirements.txt      # Python-Abhängigkeiten
├── .env                  # Umgebungsvariablen (API-Key)
├── series_tracker.db     # SQLite-Datenbank (wird erstellt)
├── templates/
│   └── index.html        # HTML-Template
└── static/
    ├── css/
    │   └── style.css     # Styling
    └── js/
        └── app.js        # Frontend-Logik
```

## API-Endpunkte

- `GET /` - Hauptseite
- `GET /api/search?query=<titel>` - Serien suchen
- `GET /api/series` - Alle getrackte Serien
- `POST /api/series` - Serie hinzufügen
- `DELETE /api/series/<id>` - Serie löschen
- `POST /api/series/<id>/refresh` - Serie aktualisieren
- `GET /api/calendar?year=<jahr>&month=<monat>` - Kalender-Daten

## Technologie-Stack

- **Backend**: Flask (Python)
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Datenbank**: SQLite
- **API**: The Movie Database (TMDB)

## Troubleshooting

### Keine Suchergebnisse

- Prüfe deine Internetverbindung
- Stelle sicher, dass der API-Key in der `.env` Datei korrekt ist
- Überprüfe die Browser-Konsole auf Fehler

### Keine kommenden Episoden gefunden

- **Automatische wöchentliche Berechnung**: Wenn TMDB alle Episoden mit dem gleichen Datum markiert (z.B. bei neuen Peacock-Serien), berechnet die App automatisch wöchentliche Release-Termine ab dem Startdatum
- Die App zeigt auch Episoden der letzten 30 Tage, um kürzlich gestartete Serien zu erfassen
- Klicke auf "Aktualisieren" bei der Serie, um die neuesten Daten zu laden

### Datenbank-Fehler

- Lösche die `series_tracker.db` Datei und führe `python database.py` erneut aus

### Server startet nicht

- Stelle sicher, dass Port 5000 nicht bereits belegt ist
- Überprüfe, ob alle Abhängigkeiten installiert sind

## Lizenz

Dieses Projekt nutzt die TMDB API, ist aber nicht von TMDB unterstützt oder zertifiziert.

## Erweiterungsmöglichkeiten

- Benachrichtigungen für neue Episoden
- Export/Import-Funktion
- Mehrere Benutzer
- Streaming-Service Integration
- Watched/Unwatched Status
- Bewertungssystem
