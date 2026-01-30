"""
Fix script for A Knight of the Seven Kingdoms (Game of Thrones Prequel).
Streaming: HBO Max / WOW Germany
US Release: Sundays
Germany Release: +1 day = Mondays (due to timezone difference)
"""
import database
from datetime import datetime, timedelta

database.init_db()

# Find the series (try different possible titles)
series = database.get_all_series()
possible_titles = ['KNIGHT', 'SEVEN KINGDOMS', 'GAME OF THRONES']

knight_series = None
for s in series:
    if any(title in s['title'].upper() for title in possible_titles):
        knight_series = s
        break

if not knight_series:
    print("A Knight of the Seven Kingdoms nicht gefunden!")
    print("Bitte füge die Serie zuerst in der Web-App hinzu.")
    print("\nSuche nach: 'A Knight of the Seven Kingdoms' oder 'Game of Thrones'")
    exit()

series_id = knight_series['id']
print(f"Updating: {knight_series['title']} (ID: {series_id})")

# Get all episodes and shift them by +1 day (US Sunday → Germany Monday)
episodes = database.get_episodes_for_series(series_id)

if not episodes:
    print("\nKeine Episoden gefunden!")
    print("Die Serie wurde hinzugefügt, aber TMDB hat noch keine Episode-Daten.")
    exit()

print("\nVerschiebe alle Episoden um +1 Tag (US → Deutschland):")
print("US Sonntag → Deutschland Montag\n")

for ep in episodes:
    try:
        old_date = datetime.strptime(ep['air_date'], '%Y-%m-%d').date()
        new_date = old_date + timedelta(days=1)

        database.update_episode_date(
            series_id=series_id,
            season_number=ep['season_number'],
            episode_number=ep['episode_number'],
            new_air_date=new_date.strftime('%Y-%m-%d')
        )

        print(f"S{ep['season_number']:02d}E{ep['episode_number']:02d}: "
              f"{ep['air_date']} ({old_date.strftime('%a')}) → "
              f"{new_date.strftime('%Y-%m-%d')} ({new_date.strftime('%a')})")

    except Exception as e:
        print(f"Fehler bei Episode {ep['episode_number']}: {e}")

print("\n[OK] A Knight of the Seven Kingdoms auf Deutschland-Zeiten angepasst!")
print("WOW Germany: Neue Folgen montags\n")
