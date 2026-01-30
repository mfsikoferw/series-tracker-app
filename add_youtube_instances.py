import sqlite3

DATABASE_NAME = 'series_tracker.db'

def create_youtube_instances_table():
    """Create youtube_instances table for tracking individual occurrences of recurring videos."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    try:
        # Create youtube_instances table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS youtube_instances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                youtube_video_id INTEGER NOT NULL,
                watch_date DATE NOT NULL,
                watched INTEGER DEFAULT 0,
                FOREIGN KEY (youtube_video_id) REFERENCES youtube_videos (id) ON DELETE CASCADE,
                UNIQUE(youtube_video_id, watch_date)
            )
        ''')
        conn.commit()
        print("youtube_instances Tabelle erfolgreich erstellt!")

    except Exception as e:
        print(f"Fehler: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    create_youtube_instances_table()
