"""
Tool to manually adjust episode air dates.
Use this when TMDB data doesn't match your local streaming service release dates.
"""
import database
from datetime import datetime, timedelta

def list_all_series():
    """List all tracked series."""
    series = database.get_all_series()
    print("\n=== Gespeicherte Serien ===")
    for s in series:
        print(f"[{s['id']}] {s['title']}")
    return series

def show_episodes(series_id):
    """Show all episodes for a series."""
    series = database.get_series_by_id(series_id)
    if not series:
        print("Serie nicht gefunden!")
        return

    episodes = database.get_episodes_for_series(series_id)
    print(f"\n=== Episoden von '{series['title']}' ===")
    for ep in episodes:
        print(f"S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['title']} - {ep['air_date']}")

def adjust_all_episodes_by_days(series_id, days_offset):
    """Adjust all episodes by adding/subtracting days."""
    episodes = database.get_episodes_for_series(series_id)

    print(f"\nVerschiebe alle Episoden um {days_offset} Tage...")

    for ep in episodes:
        old_date = datetime.strptime(ep['air_date'], '%Y-%m-%d').date()
        new_date = old_date + timedelta(days=days_offset)

        database.update_episode_date(
            series_id=series_id,
            season_number=ep['season_number'],
            episode_number=ep['episode_number'],
            new_air_date=new_date.strftime('%Y-%m-%d')
        )

        print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['air_date']} -> {new_date.strftime('%Y-%m-%d')}")

    print(f"\n✓ {len(episodes)} Episoden aktualisiert!")

def main():
    """Interactive menu."""
    database.init_db()

    while True:
        print("\n" + "="*50)
        print("Episode Adjustment Tool")
        print("="*50)
        print("1. Alle Serien anzeigen")
        print("2. Episoden einer Serie anzeigen")
        print("3. Alle Episoden um X Tage verschieben")
        print("4. Beenden")

        choice = input("\nWähle eine Option (1-4): ").strip()

        if choice == '1':
            list_all_series()

        elif choice == '2':
            series_id = input("Serie ID: ").strip()
            try:
                show_episodes(int(series_id))
            except ValueError:
                print("Ungültige ID!")

        elif choice == '3':
            series_id = input("Serie ID: ").strip()
            days = input("Tage verschieben (+/- Zahl): ").strip()

            try:
                series_id = int(series_id)
                days_offset = int(days)

                # Zeige Preview
                show_episodes(series_id)
                confirm = input(f"\nAlle Episoden um {days_offset} Tage verschieben? (j/n): ").strip().lower()

                if confirm == 'j':
                    adjust_all_episodes_by_days(series_id, days_offset)
                    show_episodes(series_id)
                else:
                    print("Abgebrochen.")

            except ValueError:
                print("Ungültige Eingabe!")

        elif choice == '4':
            print("\nTschüss!")
            break

        else:
            print("Ungültige Option!")

if __name__ == '__main__':
    main()
