"""
Automatic update script for series episodes.
Run this script periodically (e.g., daily via cron/Task Scheduler) to update episode data.
"""
import database
import tmdb_api
from datetime import datetime

def update_all_series():
    """Update episode data for all tracked series."""
    print(f"Starting update at {datetime.now()}")

    database.init_db()
    series_list = database.get_all_series()

    print(f"Found {len(series_list)} series to update")

    for series in series_list:
        print(f"\nUpdating: {series['title']}")

        try:
            # Get upcoming episodes from TMDB
            upcoming_episodes = tmdb_api.get_upcoming_episodes(series['tmdb_id'], limit=50)

            # Update episodes in database
            episodes_added = 0
            for episode in upcoming_episodes:
                database.add_episode(
                    series_id=series['id'],
                    season_number=episode['season_number'],
                    episode_number=episode['episode_number'],
                    title=episode['title'],
                    air_date=episode['air_date']
                )
                episodes_added += 1

            print(f"  Added/updated {episodes_added} episodes")

        except Exception as e:
            print(f"  Error updating {series['title']}: {e}")

    print(f"\nUpdate completed at {datetime.now()}")

if __name__ == '__main__':
    update_all_series()
