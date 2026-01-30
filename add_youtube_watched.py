import sqlite3

DATABASE_NAME = 'series_tracker.db'

def add_youtube_watched_column():
    """Add watched column to youtube_videos table."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    try:
        # Check if column already exists
        cursor.execute("PRAGMA table_info(youtube_videos)")
        columns = [column[1] for column in cursor.fetchall()]

        if 'watched' not in columns:
            cursor.execute('ALTER TABLE youtube_videos ADD COLUMN watched INTEGER DEFAULT 0')
            conn.commit()
            print("Watched-Spalte erfolgreich zu youtube_videos hinzugefügt!")
        else:
            print("Watched-Spalte existiert bereits.")

    except Exception as e:
        print(f"Fehler: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_youtube_watched_column()
