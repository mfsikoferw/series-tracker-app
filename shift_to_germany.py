"""
Shift all episodes by +1 day for German streaming services.
Use this after adding a series with US release dates.

WHY: Due to timezone differences, many streaming services release content
in Germany one day later than in the US.

Examples:
- US Monday release → Germany Tuesday
- US Sunday release → Germany Monday
"""
import database

def shift_series_to_germany(series_id, days_offset=1):
    """Shift all episodes of a series by specified days (default: +1 for Germany)."""
    from datetime import datetime, timedelta

    series = database.get_series_by_id(series_id)
    if not series:
        print(f"Serie mit ID {series_id} nicht gefunden!")
        return

    episodes = database.get_episodes_for_series(series_id)

    if not episodes:
        print(f"Keine Episoden für '{series['title']}' gefunden!")
        return

    print(f"\n{'='*60}")
    print(f"Serie: {series['title']}")
    print(f"Verschiebung: +{days_offset} Tag(e) (US → Deutschland)")
    print(f"{'='*60}\n")

    updated = 0
    for ep in episodes:
        try:
            old_date = datetime.strptime(ep['air_date'], '%Y-%m-%d').date()
            new_date = old_date + timedelta(days=days_offset)

            database.update_episode_date(
                series_id=series_id,
                season_number=ep['season_number'],
                episode_number=ep['episode_number'],
                new_air_date=new_date.strftime('%Y-%m-%d')
            )

            print(f"S{ep['season_number']:02d}E{ep['episode_number']:02d}: "
                  f"{ep['air_date']} ({old_date.strftime('%a')}) → "
                  f"{new_date.strftime('%Y-%m-%d')} ({new_date.strftime('%a')})")

            updated += 1

        except Exception as e:
            print(f"Fehler bei S{ep['season_number']:02d}E{ep['episode_number']:02d}: {e}")

    print(f"\n[OK] {updated} Episoden aktualisiert!")
    print(f"Browser aktualisieren (F5) um Änderungen zu sehen.\n")

def main():
    """Interactive mode."""
    database.init_db()

    print("\n" + "="*60)
    print("US → Deutschland Zeitverschiebung")
    print("="*60)
    print("\nDieses Tool verschiebt alle Episoden einer Serie um +1 Tag")
    print("(z.B. US Montag → Deutschland Dienstag)\n")

    # Liste alle Serien
    series_list = database.get_all_series()

    if not series_list:
        print("Keine Serien in der Datenbank!")
        return

    print("Verfügbare Serien:")
    for s in series_list:
        print(f"  [{s['id']}] {s['title']}")

    print()
    series_id = input("Serie ID: ").strip()

    try:
        series_id = int(series_id)

        # Optional: Andere Verschiebung
        days = input("Tage verschieben [Standard: 1]: ").strip()
        days_offset = int(days) if days else 1

        confirm = input(f"\nAlle Episoden um +{days_offset} Tag(e) verschieben? (j/n): ").strip().lower()

        if confirm == 'j':
            shift_series_to_germany(series_id, days_offset)
        else:
            print("Abgebrochen.")

    except ValueError:
        print("Ungültige Eingabe!")

if __name__ == '__main__':
    main()
