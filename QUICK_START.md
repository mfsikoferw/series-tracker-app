# 🚀 Quick Start Guide

## Erste Schritte

### 1. App starten
```bash
python app.py
```
Oder doppelklick auf `start.bat`

Öffne dann: **http://127.0.0.1:5000**

---

## Serie hinzufügen - KOMPLETTER Workflow

### Beispiel: "Shrinking" (Apple TV+ Deutschland)

#### Schritt 1: In der Web-App hinzufügen
1. Gehe zu http://127.0.0.1:5000
2. Suche: "Shrinking"
3. Klicke auf die Serie
4. Warte kurz → Serie wird mit US-Daten hinzugefügt

#### Schritt 2: ⚠️ ZEITVERSCHIEBUNG anwenden
```bash
python shift_to_germany.py
```

- Serie auswählen: `2` (oder die ID von Shrinking)
- Tage verschieben: `1` (Enter drücken für Standard)
- Bestätigen: `j`

**Warum?** US Montag → Deutschland Dienstag (+1 Tag wegen Zeitzone)

#### Schritt 3: Browser aktualisieren
Drücke **F5** im Browser

**Fertig!** 🎉 Episoden erscheinen an den korrekten deutschen Terminen.

---

## Beispiele für verschiedene Serien

### Apple TV+ Serie (z.B. Shrinking, Ted Lasso)
```bash
# 1. In Web-App hinzufügen
# 2. Zeitverschiebung:
python shift_to_germany.py
# Serie wählen, +1 Tag bestätigen
```

### WOW/HBO Serie (z.B. Knight of the Seven Kingdoms)
```bash
# 1. In Web-App hinzufügen
# 2. Zeitverschiebung:
python shift_to_germany.py
# Serie wählen, +1 Tag bestätigen
```

### WOW Original (z.B. PONIES - 2 Episoden/Woche)
```bash
# 1. In Web-App hinzufügen
# 2. Fertiges Fix-Skript:
python fix_ponies_dates.py
```

### Netflix (meist kein Offset nötig)
```bash
# 1. In Web-App hinzufügen
# 2. Fertig! (Netflix released oft weltweit gleichzeitig)
```

---

## Häufige Fragen

### Woher weiß ich, ob ich +1 Tag brauche?

**Braucht +1 Tag (USA → Deutschland):**
- Apple TV+ ✅
- WOW (HBO/Max Content) ✅
- Paramount+ ✅
- Disney+ (bei US-Premieres) ✅

**Meist KEIN Offset:**
- Netflix (globaler Midnight Release)
- Deutsche Produktionen (RTL+, Sky Deutschland)

**Im Zweifel:** Einfach +1 Tag machen und im Kalender prüfen ob's passt!

### Ich habe vergessen +1 Tag zu machen?

Kein Problem! Einfach nachträglich ausführen:
```bash
python shift_to_germany.py
```

### Wie sehe ich welche Serien ich habe?

In der Web-App unter "Meine Serien" oder:
```bash
python shift_to_germany.py
```
→ Zeigt alle Serien mit IDs

---

## Alle wichtigen Tools

### Nach dem Hinzufügen einer Serie:
```bash
# Zeitverschiebung USA → Deutschland (+1 Tag)
python shift_to_germany.py

# Alternative: Komplett neu setzen
python set_streaming_dates.py
```

### Fertige Fix-Skripte:
```bash
python fix_ponies_dates.py              # PONIES (WOW)
python fix_shrinking_appletv.py         # Shrinking (Apple TV+)
python fix_knight_seven_kingdoms.py     # Knight 7 Kingdoms (WOW)
```

### Wartung:
```bash
python auto_update.py    # Neue Episoden von TMDB laden
```

---

## Tipp: Kalender-Ansicht

- **Cover-Bilder** zeigen an welchen Tagen neue Episoden kommen
- **Mehrere Serien** können am selben Tag neue Folgen haben
- **Hover** über ein Cover → Zeigt Serie + Episode-Nummer
- **Pfeile** ← → zum Monat wechseln

---

## Support & Dokumentation

📚 **Detaillierte Anleitungen:**
- `WICHTIG_ZEITVERSCHIEBUNG.md` - Zeitverschiebung erklärt
- `TOOLS_UEBERSICHT.md` - Alle Tools im Detail
- `README.md` - Vollständige Dokumentation

❓ **Probleme?**
Siehe `README.md` → Troubleshooting

---

## Das war's! 🎬

Dein Serien-Tracker läuft jetzt und zeigt alle Episoden an den **korrekten deutschen Streaming-Terminen** im Kalender.

Viel Spaß beim Tracken! 📺
