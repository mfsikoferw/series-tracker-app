"""
Quick script to fix PONIES dates to match WOW Germany release schedule.
"""
import database

database.init_db()

# Get PONIES series (ID should be 1 if it's the first series added)
series = database.get_all_series()
ponies = [s for s in series if 'PONIES' in s['title'].upper()]

if not ponies:
    print("PONIES nicht gefunden!")
    exit()

ponies_id = ponies[0]['id']
print(f"Updating PONIES (ID: {ponies_id})")

# WOW Germany release schedule
# 2 episodes per week starting Friday, January 16, 2026
episodes_schedule = [
    (1, 1, '2026-01-16'),  # Episode 1 - "Second Hand News" (Friday)
    (1, 2, '2026-01-16'),  # Episode 2 - "Hanging on the Telephone" (Friday)
    (1, 3, '2026-01-23'),  # Episode 3 - "Backstreets" (Friday)
    (1, 4, '2026-01-23'),  # Episode 4 - "Don't Go Breaking My Heart" (Friday)
    (1, 5, '2026-01-30'),  # Episode 5 - "Turn the Beat Around" (Friday)
    (1, 6, '2026-01-30'),  # Episode 6 - "Night Moves" (Friday)
    (1, 7, '2026-02-06'),  # Episode 7 - "Livin' Thing" (Friday)
    (1, 8, '2026-02-06'),  # Episode 8 - "The Stranger" (Friday)
]

print("\nAktualisiere Episoden-Daten:")
for season, episode, air_date in episodes_schedule:
    database.update_episode_date(
        series_id=ponies_id,
        season_number=season,
        episode_number=episode,
        new_air_date=air_date
    )
    print(f"  S{season:02d}E{episode:02d}: {air_date}")

print("\n[OK] PONIES Episoden aktualisiert fuer WOW Germany Release!")
print("\nÜberprüfung:")

episodes = database.get_episodes_for_series(ponies_id)
for ep in episodes:
    print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['title']} - {ep['air_date']}")
