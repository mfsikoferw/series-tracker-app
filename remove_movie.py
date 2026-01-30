import database

# Initialize database connection
database.init_db()

# Get all series to find Eternity
all_series = database.get_all_series()

# Find and delete Eternity
for series in all_series:
    if 'eternity' in series['title'].lower():
        print(f"Lösche: {series['title']} (ID: {series['id']})")
        database.delete_series(series['id'])
        print("Erfolgreich gelöscht!")
        break
else:
    print("Eternity nicht gefunden")

# Show remaining series
print("\nVerbleibende Serien/Filme:")
remaining = database.get_all_series()
for s in remaining:
    media_type = s.get('media_type', 'tv')
    print(f"- {s['title']} ({media_type})")
