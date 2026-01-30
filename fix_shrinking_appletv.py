"""
Fix script for Shrinking Season 3 on Apple TV+ Germany.
Germany Release: Wednesdays starting January 29, 2026
"""
import database

database.init_db()

# Get Shrinking series
series = database.get_all_series()
shrinking = [s for s in series if 'SHRINKING' in s['title'].upper()]

if not shrinking:
    print("SHRINKING nicht gefunden!")
    print("Bitte füge die Serie zuerst in der Web-App hinzu.")
    exit()

shrinking_id = shrinking[0]['id']
print(f"Updating Shrinking (ID: {shrinking_id})")

# Apple TV+ Germany release schedule for Season 3
# Starting Wednesday, January 28, 2026
# 1 episode per week (Wednesdays)
episodes_schedule = [
    (3, 1, '2026-01-28'),   # Episode 1 - Wednesday
    (3, 2, '2026-02-04'),   # Episode 2 - Wednesday
    (3, 3, '2026-02-11'),   # Episode 3 - Wednesday
    (3, 4, '2026-02-18'),   # Episode 4 - Wednesday
    (3, 5, '2026-02-25'),   # Episode 5 - Wednesday
    (3, 6, '2026-03-04'),   # Episode 6 - Wednesday
    (3, 7, '2026-03-11'),   # Episode 7 - Wednesday
    (3, 8, '2026-03-18'),   # Episode 8 - Wednesday
    (3, 9, '2026-03-25'),   # Episode 9 - Wednesday
    (3, 10, '2026-04-01'),  # Episode 10 - Wednesday (Season Finale)
]

print("\nAktualisiere Episoden-Daten fuer Apple TV+ Deutschland:")
for season, episode, air_date in episodes_schedule:
    database.update_episode_date(
        series_id=shrinking_id,
        season_number=season,
        episode_number=episode,
        new_air_date=air_date
    )
    print(f"  S{season:02d}E{episode:02d}: {air_date}")

print("\n[OK] Shrinking Staffel 3 auf Apple TV+ Deutschland Termine gesetzt!")
print("Start: Mittwoch, 28. Januar 2026")
print("Neue Folgen: Jeden Mittwoch\n")

print("Ueberpruefung:")
episodes = database.get_episodes_for_series(shrinking_id)
for ep in episodes:
    if ep['season_number'] == 3:  # Only show Season 3
        print(f"  S{ep['season_number']:02d}E{ep['episode_number']:02d}: {ep['title']} - {ep['air_date']}")
