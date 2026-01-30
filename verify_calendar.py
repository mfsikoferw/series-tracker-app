"""Verify calendar display for PONIES."""
import database

database.init_db()

print("\n=== PONIES im Kalender - Januar 2026 ===")
episodes = database.get_episodes_by_date_range('2026-01-01', '2026-01-31')
for ep in episodes:
    print(f"{ep['air_date']}: {ep['series_title']} S{ep['season_number']:02d}E{ep['episode_number']:02d} - {ep['title']}")

print("\n=== PONIES im Kalender - Februar 2026 ===")
episodes = database.get_episodes_by_date_range('2026-02-01', '2026-02-28')
for ep in episodes:
    print(f"{ep['air_date']}: {ep['series_title']} S{ep['season_number']:02d}E{ep['episode_number']:02d} - {ep['title']}")
