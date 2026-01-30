import tmdb_api
import json
from datetime import datetime

# Suche nach Ponies
print("=== Suche nach 'Ponies' ===")
results = tmdb_api.search_series('Ponies')
print(f"Gefunden: {len(results)} Ergebnisse\n")

if results:
    for i, result in enumerate(results[:3]):
        print(f"[{i+1}] {result.get('name')} (ID: {result.get('id')})")
        print(f"    First Air Date: {result.get('first_air_date')}")
        print(f"    Overview: {result.get('overview', 'N/A')[:100]}...")
        print()

    # Nimm das erste Ergebnis für Details
    tmdb_id = results[0].get('id')
    print(f"\n=== Details für '{results[0].get('name')}' (ID: {tmdb_id}) ===")

    details = tmdb_api.get_series_details(tmdb_id)
    if details:
        print(f"Status: {details.get('status')}")
        print(f"Number of Seasons: {details.get('number_of_seasons')}")
        print(f"Number of Episodes: {details.get('number_of_episodes')}")
        print(f"Last Air Date: {details.get('last_air_date')}")
        print(f"Next Episode to Air: {details.get('next_episode_to_air')}")

        if details.get('seasons'):
            print(f"\nSeasons ({len(details.get('seasons'))}):")
            for season in details.get('seasons'):
                print(f"  Season {season.get('season_number')}: {season.get('episode_count')} episodes")
                print(f"    Air Date: {season.get('air_date')}")

        print(f"\n=== Alle Episoden ===")
        all_episodes = tmdb_api.get_all_episodes(tmdb_id)
        print(f"Total episodes gefunden: {len(all_episodes)}")

        if all_episodes:
            print("\nErste 5 Episoden:")
            for ep in all_episodes[:5]:
                print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['title']} - {ep['air_date']}")

            print("\nLetzte 5 Episoden:")
            for ep in all_episodes[-5:]:
                print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['title']} - {ep['air_date']}")

        print(f"\n=== Upcoming Episoden ===")
        upcoming = tmdb_api.get_upcoming_episodes(tmdb_id, limit=50)
        print(f"Upcoming episodes: {len(upcoming)}")

        if upcoming:
            for ep in upcoming[:10]:
                print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['title']} - {ep['air_date']}")
        else:
            print("Keine upcoming Episoden gefunden!")
            print(f"Heutiges Datum: {datetime.now().date()}")

            # Prüfe ob es Episoden ohne Datum gibt
            no_date = [ep for ep in all_episodes if not ep['air_date']]
            print(f"Episoden ohne Air Date: {len(no_date)}")
else:
    print("Keine Ergebnisse gefunden!")
