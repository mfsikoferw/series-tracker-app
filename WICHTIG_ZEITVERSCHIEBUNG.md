# ⏰ WICHTIG: Zeitverschiebung USA → Deutschland

## Das Problem

**TMDB zeigt US-Release-Termine**, aber wegen der Zeitverschiebung erscheinen Episoden in Deutschland meist **einen Tag später**.

### Beispiele:

| Serie | US Release | Deutschland | Streaming-Dienst |
|-------|-----------|-------------|------------------|
| Shrinking Staffel 3 | Montag (27.01.) | **Dienstag (28.01.)** | Apple TV+ |
| A Knight of the Seven Kingdoms | Sonntag | **Montag** | WOW (HBO Max) |
| The Last of Us | Sonntag | **Montag** | WOW (HBO) |
| Ted Lasso | Mittwoch | **Donnerstag** | Apple TV+ |

### Warum?

- US Pacific Time (PST/PDT): UTC-8 / UTC-7
- Deutschland (CET/CEST): UTC+1 / UTC+2
- **Zeitunterschied: 9-10 Stunden**

Wenn eine Serie in den USA um 21:00 Uhr (9 PM) released, ist es in Deutschland bereits der nächste Tag.

---

## Lösungen

### Option 1: Automatisches Tool (EINFACHSTE)

Nach dem Hinzufügen einer Serie in der App:

```bash
python shift_to_germany.py
```

**Das Tool:**
- Zeigt alle deine Serien
- Wähle die Serie aus
- Verschiebt automatisch alle Episoden um +1 Tag
- Zeigt Vorher/Nachher mit Wochentag an

**Beispiel-Output:**
```
S03E01: 2026-01-27 (Mon) → 2026-01-28 (Tue)
S03E02: 2026-02-03 (Mon) → 2026-02-04 (Tue)
```

---

### Option 2: Manuelle Anpassung

Mit dem interaktiven Tool:

```bash
python set_streaming_dates.py
```

Gib einfach das deutsche Startdatum ein (z.B. 28.01. statt 27.01.)

---

### Option 3: Vorgefertigte Fix-Skripte

Für häufige Serien gibt es fertige Skripte:

```bash
# Shrinking (Apple TV+ Deutschland)
python fix_shrinking_appletv.py

# A Knight of the Seven Kingdoms (WOW Deutschland)
python fix_knight_seven_kingdoms.py

# PONIES (WOW Deutschland)
python fix_ponies_dates.py
```

---

## Workflow: Neue Serie hinzufügen

### ✅ EMPFOHLENER WORKFLOW:

1. **Serie in Web-App hinzufügen**
   - http://127.0.0.1:5000
   - Serie suchen und hinzufügen
   - (Bekommt automatisch US-TMDB-Daten)

2. **Zeitverschiebung anwenden**
   ```bash
   python shift_to_germany.py
   ```
   - Serie auswählen
   - Bestätigen (verschiebt um +1 Tag)

3. **Browser aktualisieren (F5)**
   - Episoden erscheinen an den richtigen deutschen Terminen

---

## Welche Streaming-Dienste brauchen +1 Tag?

### ✅ Zeitverschiebung nötig:
- **Apple TV+** (US-Service → Deutschland +1 Tag)
- **WOW** (HBO/Max Content → Deutschland +1 Tag)
- **Paramount+** (US-Service → Deutschland +1 Tag)
- **Disney+** (meist, bei US-Premieres)

### ⚠️ Unterschiedlich:
- **Netflix**: Oft globaler Midnight-Release (gleichzeitiger Start weltweit)
- **Prime Video**: Variiert je nach Produktion

### 🇩🇪 Keine Zeitverschiebung:
- **Sky Deutschland** (deutsche Ausstrahlungszeiten)
- **RTL+** (deutsche Produktionen)
- **ARD/ZDF Mediathek**

---

## Tipp: Release-Zeiten prüfen

Um sicher zu gehen, welcher Tag in Deutschland gilt:

1. **In der Streaming-App nachsehen** (genaueste Info)
2. **fernsehserien.de** - oft mit deutschen Terminen
3. **Reddit** der Serie - Community weiß meist Bescheid

---

## Technischer Hintergrund

Die Zeitverschiebung ist im Code optional:

```python
# In tmdb_api.py
episodes = get_all_episodes(tmdb_id, germany_offset=True)
```

Das `shift_to_germany.py` Tool macht genau das - es lädt die Episoden und verschiebt sie um +1 Tag.
