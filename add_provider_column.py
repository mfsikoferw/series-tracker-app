import sqlite3

DATABASE_NAME = 'series_tracker.db'

def add_provider_column():
    """Add provider column to episodes table."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    try:
        # Check if column already exists
        cursor.execute("PRAGMA table_info(episodes)")
        columns = [column[1] for column in cursor.fetchall()]

        if 'provider' not in columns:
            cursor.execute('ALTER TABLE episodes ADD COLUMN provider TEXT')
            conn.commit()
            print("Provider-Spalte erfolgreich hinzugefügt!")
        else:
            print("Provider-Spalte existiert bereits.")

    except Exception as e:
        print(f"Fehler: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_provider_column()
