"""
Universal tool to set streaming release dates for any series.
Supports: WOW, Netflix, Apple TV+, Prime Video, Disney+, etc.
"""
import database
from datetime import datetime

def find_series(search_term):
    """Find series by partial name match."""
    series_list = database.get_all_series()
    matches = [s for s in series_list if search_term.upper() in s['title'].upper()]
    return matches

def set_weekly_releases(series_id, start_date, episodes_per_week=1, total_episodes=None):
    """
    Set weekly release schedule for a series.

    Args:
        series_id: Database ID of the series
        start_date: First release date (format: 'YYYY-MM-DD')
        episodes_per_week: How many episodes per week (default: 1)
        total_episodes: Limit to first N episodes (default: all)
    """
    episodes = database.get_episodes_for_series(series_id)

    if total_episodes:
        episodes = episodes[:total_episodes]

    start = datetime.strptime(start_date, '%Y-%m-%d').date()

    print(f"\nSetze wöchentliche Releases ab {start_date}:")
    print(f"  {episodes_per_week} Episode(n) pro Woche")
    print(f"  {len(episodes)} Episoden insgesamt\n")

    from datetime import timedelta

    for i, ep in enumerate(episodes):
        week = i // episodes_per_week
        release_date = start + timedelta(weeks=week)

        database.update_episode_date(
            series_id=series_id,
            season_number=ep['season_number'],
            episode_number=ep['episode_number'],
            new_air_date=release_date.strftime('%Y-%m-%d')
        )

        print(f"S{ep['season_number']:02d}E{ep['episode_number']:02d}: {release_date.strftime('%Y-%m-%d')} ({release_date.strftime('%a')})")

def main():
    """Interactive setup."""
    database.init_db()

    print("="*60)
    print("Streaming Release Dates - Setup Tool")
    print("="*60)

    # Schritt 1: Serie finden
    print("\n1. Welche Serie möchtest du anpassen?")
    series_list = database.get_all_series()

    if not series_list:
        print("Keine Serien in der Datenbank!")
        return

    print("\nVerfügbare Serien:")
    for s in series_list:
        print(f"  [{s['id']}] {s['title']}")

    series_id = input("\nSerie ID: ").strip()

    try:
        series_id = int(series_id)
        series = database.get_series_by_id(series_id)

        if not series:
            print("Serie nicht gefunden!")
            return

        print(f"\nAusgewählt: {series['title']}")

    except ValueError:
        print("Ungültige ID!")
        return

    # Schritt 2: Streaming-Dienst
    print("\n2. Streaming-Dienst:")
    print("  1 = WOW")
    print("  2 = Apple TV+")
    print("  3 = Netflix")
    print("  4 = Prime Video")
    print("  5 = Disney+")
    print("  6 = Sonstiges")

    service = input("\nWähle (1-6): ").strip()

    service_names = {
        '1': 'WOW',
        '2': 'Apple TV+',
        '3': 'Netflix',
        '4': 'Prime Video',
        '5': 'Disney+',
        '6': 'Sonstiges'
    }

    service_name = service_names.get(service, 'Unknown')
    print(f"\nStreaming-Dienst: {service_name} (Deutschland)")

    # Schritt 3: Release-Muster
    print("\n3. Release-Muster:")
    print("  1 = Alle Episoden auf einmal (Binge-Release)")
    print("  2 = 1 Episode pro Woche")
    print("  3 = 2 Episoden pro Woche")
    print("  4 = 3 Episoden pro Woche")
    print("  5 = Eigenes Muster")

    pattern = input("\nWähle (1-5): ").strip()

    if pattern == '1':
        episodes_per_week = 999  # All at once
    elif pattern == '2':
        episodes_per_week = 1
    elif pattern == '3':
        episodes_per_week = 2
    elif pattern == '4':
        episodes_per_week = 3
    elif pattern == '5':
        try:
            episodes_per_week = int(input("Episoden pro Woche: ").strip())
        except ValueError:
            print("Ungültige Eingabe!")
            return
    else:
        print("Ungültige Option!")
        return

    # Schritt 4: Start-Datum
    print("\n4. Erstes Release-Datum (Format: YYYY-MM-DD)")
    print("   Beispiel: 2026-01-16")

    start_date = input("\nStartdatum: ").strip()

    try:
        # Validate date format
        datetime.strptime(start_date, '%Y-%m-%d')
    except ValueError:
        print("Ungültiges Datum!")
        return

    # Schritt 5: Bestätigung
    print("\n" + "="*60)
    print("ZUSAMMENFASSUNG")
    print("="*60)
    print(f"Serie:        {series['title']}")
    print(f"Dienst:       {service_name} (Deutschland)")
    print(f"Start:        {start_date}")

    if episodes_per_week == 999:
        print(f"Muster:       Alle Episoden auf einmal")
    else:
        print(f"Muster:       {episodes_per_week} Episode(n) pro Woche")

    print("="*60)

    confirm = input("\nFortfahren? (j/n): ").strip().lower()

    if confirm != 'j':
        print("Abgebrochen.")
        return

    # Ausführen
    set_weekly_releases(series_id, start_date, episodes_per_week)

    print(f"\n[OK] Release-Daten aktualisiert!")
    print("\nAktualisiere jetzt deinen Browser (F5) um die Änderungen zu sehen.")

if __name__ == '__main__':
    main()
