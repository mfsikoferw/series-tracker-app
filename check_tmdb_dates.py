"""Check what dates TMDB currently provides for series."""
import tmdb_api
from datetime import datetime, timedelta

def check_series(search_term):
    print(f"\n{'='*60}")
    print(f"Checking: {search_term}")
    print('='*60)

    results = tmdb_api.search_series(search_term)
    if not results:
        print("Not found!")
        return

    series = results[0]
    tmdb_id = series['id']

    print(f"Series: {series['name']}")
    print(f"TMDB ID: {tmdb_id}")

    # Get episodes without germany offset
    episodes = tmdb_api.get_all_episodes(tmdb_id, auto_calculate_weekly=False, germany_offset=False)

    if episodes:
        print(f"\nFirst 5 episodes (RAW TMDB data):")
        for ep in episodes[:5]:
            if ep['air_date']:
                try:
                    date_obj = datetime.strptime(ep['air_date'], '%Y-%m-%d')
                    weekday = date_obj.strftime('%A')
                    print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['air_date']} ({weekday})")
                except:
                    print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['air_date']}")
    else:
        print("No episodes found!")

    # Now with auto-calculate
    episodes = tmdb_api.get_all_episodes(tmdb_id, auto_calculate_weekly=True, germany_offset=False)

    if episodes:
        print(f"\nWith auto_calculate_weekly=True:")
        for ep in episodes[:5]:
            if ep['air_date']:
                try:
                    date_obj = datetime.strptime(ep['air_date'], '%Y-%m-%d')
                    weekday = date_obj.strftime('%A')
                    print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['air_date']} ({weekday})")
                except:
                    print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['air_date']}")

    # Now with germany offset
    episodes = tmdb_api.get_all_episodes(tmdb_id, auto_calculate_weekly=True, germany_offset=True)

    if episodes:
        print(f"\nWith germany_offset=True (+1 day):")
        for ep in episodes[:5]:
            if ep['air_date']:
                try:
                    date_obj = datetime.strptime(ep['air_date'], '%Y-%m-%d')
                    weekday = date_obj.strftime('%A')
                    print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['air_date']} ({weekday})")
                except:
                    print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['air_date']}")

# Check both series
check_series('Shrinking')
check_series('A Knight of the Seven Kingdoms')
check_series('PONIES')

print("\n" + "="*60)
print("Was sind die KORREKTEN deutschen Termine?")
print("="*60)
print("\nBitte teile mit:")
print("- Shrinking: Welcher Wochentag und Startdatum?")
print("- Knight: Welcher Wochentag und Startdatum?")
