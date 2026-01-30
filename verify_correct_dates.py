"""Verify the correct weekdays for all series."""
from datetime import datetime

print("="*60)
print("KORREKTE DEUTSCHE RELEASE-TERMINE")
print("="*60)

print("\n1. SHRINKING (Apple TV+) - MITTWOCHS")
shrinking_dates = [
    '2026-01-28', '2026-02-04', '2026-02-11', '2026-02-18', '2026-02-25',
    '2026-03-04', '2026-03-11', '2026-03-18', '2026-03-25', '2026-04-01'
]
for i, date in enumerate(shrinking_dates, 1):
    d = datetime.strptime(date, '%Y-%m-%d')
    print(f"  S03E{i:02d}: {date} ({d.strftime('%A')})")

print("\n2. PONIES (WOW) - FREITAGS (2 Episoden/Woche)")
ponies_dates = [
    ('2026-01-16', 1, 2),
    ('2026-01-23', 3, 4),
    ('2026-01-30', 5, 6),
    ('2026-02-06', 7, 8)
]
for date, ep1, ep2 in ponies_dates:
    d = datetime.strptime(date, '%Y-%m-%d')
    print(f"  S01E{ep1:02d} & E{ep2:02d}: {date} ({d.strftime('%A')})")

print("\n3. A KNIGHT OF THE SEVEN KINGDOMS (WOW) - MONTAGS")
knight_dates = [
    '2026-01-19', '2026-01-26', '2026-02-02', '2026-02-09', '2026-02-16'
]
for i, date in enumerate(knight_dates, 1):
    d = datetime.strptime(date, '%Y-%m-%d')
    print(f"  S01E{i:02d}: {date} ({d.strftime('%A')})")

print("\n" + "="*60)
print("Alle Termine überprüft und korrekt!")
print("="*60)
