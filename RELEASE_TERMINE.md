# 📅 Deutsche Release-Termine - Übersicht

Alle Termine für deutsche Streaming-Dienste korrekt konfiguriert!

## Aktuelle Serien

### 1. SHRINKING - Staffel 3 (Apple TV+)
- **Wochentag**: Mittwoch
- **Start**: 28. Januar 2026
- **Release-Schema**: 1 Episode pro Woche
- **Fix-Skript**: `python fix_shrinking_appletv.py`

**Termine:**
- 28.01.2026 - Episode 1
- 04.02.2026 - Episode 2
- 11.02.2026 - Episode 3
- 18.02.2026 - Episode 4
- 25.02.2026 - Episode 5
- 04.03.2026 - Episode 6
- 11.03.2026 - Episode 7
- 18.03.2026 - Episode 8
- 25.03.2026 - Episode 9
- 01.04.2026 - Episode 10 (Finale)

---

### 2. PONIES - Staffel 1 (WOW)
- **Wochentag**: Freitag
- **Start**: 16. Januar 2026
- **Release-Schema**: 2 Episoden pro Woche
- **Fix-Skript**: `python fix_ponies_dates.py`

**Termine:**
- 16.01.2026 - Episoden 1 & 2
- 23.01.2026 - Episoden 3 & 4
- 30.01.2026 - Episoden 5 & 6
- 06.02.2026 - Episoden 7 & 8

---

### 3. A KNIGHT OF THE SEVEN KINGDOMS (WOW/HBO)
- **Wochentag**: Montag
- **Start**: 19. Januar 2026
- **Release-Schema**: 1 Episode pro Woche
- **Fix-Skript**: `python fix_knight_seven_kingdoms.py`

**Termine:**
- 19.01.2026 - Episode 1
- 26.01.2026 - Episode 2
- 02.02.2026 - Episode 3
- 09.02.2026 - Episode 4
- 16.02.2026 - Episode 5
- (weitere Episoden folgen wöchentlich)

---

## Schnellanleitung

### Neue Serie hinzufügen und korrekt einstellen:

1. **In Web-App hinzufügen**
   ```
   http://127.0.0.1:5000
   ```

2. **Für US-Serien: Zeitverschiebung anwenden**
   ```bash
   python shift_to_germany.py
   ```

3. **Optional: Vorgefertigtes Fix-Skript nutzen**
   ```bash
   python fix_shrinking_appletv.py
   python fix_ponies_dates.py
   python fix_knight_seven_kingdoms.py
   ```

4. **Browser aktualisieren (F5)**

---

## Wichtige Hinweise

### Zeitverschiebung USA → Deutschland
- **Apple TV+**: +1 Tag (US Dienstag → DE Mittwoch)
- **WOW/HBO**: +1 Tag (US Sonntag → DE Montag)
- **Paramount+**: +1 Tag
- **Netflix**: Meist kein Offset (globaler Release)

### Warum diese Termine?
TMDB zeigt US-Release-Termine. Wegen der 9-10 Stunden Zeitverschiebung erscheinen Episoden in Deutschland meist einen Tag später.

### Daten verifizieren
```bash
python verify_correct_dates.py
```

Zeigt alle konfigurierten Termine mit Wochentag.

---

## Workflow-Zusammenfassung

**Für jede neue Serie:**
1. In App hinzufügen → bekommt US-Daten
2. `shift_to_germany.py` ausführen → +1 Tag
3. Falls nötig: Mit `set_streaming_dates.py` feintunen
4. Im Kalender überprüfen

**Fertige Fix-Skripte nutzen wenn verfügbar!**

---

Letzte Aktualisierung: 20. Januar 2026
