# Tools-Übersicht

## Hauptanwendung

### `start.bat` oder `python app.py`
Startet den Serien-Tracker Webserver auf http://127.0.0.1:5000

**Funktionen:**
- Serien suchen und hinzufügen
- Serien verwalten (aktualisieren, löschen)
- Kalenderansicht mit Release-Terminen

---

## Release-Daten Tools

### ⏰ `shift_to_germany.py` (WICHTIGSTE TOOL!)
**Zeitverschiebung USA → Deutschland (+1 Tag)**

```bash
python shift_to_germany.py
```

**⚠️ WICHTIG:** Wegen Zeitverschiebung erscheinen US-Serien in Deutschland meist einen Tag später!
- US Montag → Deutschland Dienstag
- US Sonntag → Deutschland Montag

**Nutze dies nach JEDEM Hinzufügen einer US-Serie:**
- Apple TV+ Serien (Shrinking, etc.)
- WOW/HBO Serien (Knight of the Seven Kingdoms, etc.)
- Paramount+ Serien

Siehe `WICHTIG_ZEITVERSCHIEBUNG.md` für Details.

---

### 🎯 `set_streaming_dates.py`
**Interaktives Tool für Streaming-Release-Termine**

```bash
python set_streaming_dates.py
```

**Nutze dies für:**
- Anpassung an deutsche Streaming-Dienste (WOW, Apple TV+, Netflix, Prime, Disney+)
- Wöchentliche Releases (1, 2, oder 3 Episoden pro Woche)
- Binge-Releases (alle auf einmal)

**Workflow:**
1. Serie auswählen
2. Streaming-Dienst wählen
3. Release-Muster festlegen
4. Startdatum eingeben
5. Bestätigen

---

### 📅 `adjust_episodes.py`
**Einfache Datumsverschiebung**

```bash
python adjust_episodes.py
```

**Nutze dies für:**
- Alle Episoden einer Serie um X Tage verschieben
- Schnelle Anpassung wenn nur ein Tag Unterschied ist

**Beispiel:**
- TMDB sagt 15.01., aber in Deutschland läuft es am 16.01.
- Einfach alle Episoden um +1 Tag verschieben

---

## Vorgefertigte Fix-Skripte

### `fix_ponies_dates.py`
Setzt PONIES auf WOW Germany Release-Termine (16.01.2026 Start, 2 Episoden/Woche, Freitags)

```bash
python fix_ponies_dates.py
```

### `fix_shrinking_appletv.py`
Setzt Shrinking Staffel 3 auf Apple TV+ Germany Termine (28.01.2026 Start, 1 Episode/Woche, Mittwochs)

```bash
python fix_shrinking_appletv.py
```

### `fix_knight_seven_kingdoms.py`
Verschiebt A Knight of the Seven Kingdoms um +1 Tag für WOW Germany (Sonntag US → Montag DE)

```bash
python fix_knight_seven_kingdoms.py
```

### Eigene Fix-Skripte erstellen
Siehe `beispiel_shrinking_appletv.md` für Anleitung

---

## Wartung & Updates

### `auto_update.py`
**Automatische Episode-Updates**

```bash
python auto_update.py
```

**Nutze dies für:**
- Regelmäßige Updates aller Serien in der Datenbank
- Neue Episoden von TMDB laden
- Kann mit Task Scheduler/cron automatisiert werden

**Hinweis:** Nach dem Update musst du ggf. Streaming-Termine neu anpassen!

---

## Test & Debug

### `debug_ponies.py`
Debug-Skript für PONIES - zeigt TMDB-Rohdaten

### `test_add_ponies.py`
Testet das Hinzufügen von PONIES zur Datenbank

### `verify_calendar.py`
Zeigt Kalender-Einträge für Januar/Februar 2026

---

## Datenbank

### `database.py`
```bash
python database.py
```

Initialisiert oder setzt die Datenbank zurück.

**⚠️ ACHTUNG:** Löscht alle Serien und Episoden!

---

## Empfohlener Workflow

### Neue Serie hinzufügen:

1. **In der Web-App suchen und hinzufügen**
   ```
   http://127.0.0.1:5000
   ```

2. **⚠️ WICHTIG: Zeitverschiebung anwenden** (für US-Serien)
   ```bash
   python shift_to_germany.py
   ```
   → Verschiebt alle Episoden um +1 Tag (US → Deutschland)

3. **Optional: Weitere Anpassungen**
   ```bash
   python set_streaming_dates.py
   ```
   → Nur wenn Release-Muster anders ist

4. **Browser aktualisieren** (F5)

### Regelmäßige Wartung:

1. **Wöchentlich: Updates prüfen**
   ```bash
   python auto_update.py
   ```

2. **Bei Bedarf: Termine nachpflegen**
   ```bash
   python set_streaming_dates.py
   ```

---

## Weitere Dokumentation

- `README.md` - Vollständige Projektdokumentation
- `WICHTIG_ZEITVERSCHIEBUNG.md` - **⚠️ ZUERST LESEN!** Zeitverschiebung USA → Deutschland
- `ANLEITUNG_STREAMING_DATES.md` - Detaillierte Streaming-Anleitung
- `beispiel_shrinking_appletv.md` - Beispiel für Apple TV+ Serien
