"""Test script to verify Ponies series can be added correctly."""
import database
import tmdb_api

# Initialize database
database.init_db()

# Search for Ponies
print("Searching for 'Ponies'...")
results = tmdb_api.search_series('Ponies')

if results:
    ponies = results[0]
    tmdb_id = ponies.get('id')
    print(f"Found: {ponies.get('name')} (ID: {tmdb_id})")

    # Get series details
    series_details = tmdb_api.get_series_details(tmdb_id)
    print(f"Status: {series_details.get('status')}")

    # Add to database
    series_id = database.add_series(
        tmdb_id=tmdb_id,
        title=series_details.get('name'),
        poster_path=series_details.get('poster_path'),
        status=series_details.get('status')
    )

    print(f"Added to database with ID: {series_id}")

    # Get upcoming episodes
    upcoming_episodes = tmdb_api.get_upcoming_episodes(tmdb_id, limit=50)
    print(f"\nUpcoming episodes found: {len(upcoming_episodes)}")

    # Add episodes to database
    for episode in upcoming_episodes:
        database.add_episode(
            series_id=series_id,
            season_number=episode['season_number'],
            episode_number=episode['episode_number'],
            title=episode['title'],
            air_date=episode['air_date']
        )
        print(f"  S{episode['season_number']:02d}E{episode['episode_number']:02d}: {episode['air_date']}")

    print(f"\n[OK] Successfully added {len(upcoming_episodes)} episodes!")

    # Test calendar query
    print("\n=== Calendar Test (January 2026) ===")
    episodes = database.get_episodes_by_date_range('2026-01-01', '2026-01-31')
    print(f"Episodes in January 2026: {len(episodes)}")
    for ep in episodes:
        print(f"  {ep['air_date']}: {ep['series_title']} S{ep['season_number']:02d}E{ep['episode_number']:02d}")

    print("\n=== Calendar Test (February 2026) ===")
    episodes = database.get_episodes_by_date_range('2026-02-01', '2026-02-28')
    print(f"Episodes in February 2026: {len(episodes)}")
    for ep in episodes:
        print(f"  {ep['air_date']}: {ep['series_title']} S{ep['season_number']:02d}E{ep['episode_number']:02d}")

else:
    print("No results found!")
