import sqlite3

DATABASE_NAME = 'series_tracker.db'

def add_recurring_date_columns():
    """Add recurring_start_date and recurring_end_date columns to youtube_videos table."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(youtube_videos)")
        columns = [col[1] for col in cursor.fetchall()]

        if 'recurring_start_date' not in columns:
            cursor.execute('ALTER TABLE youtube_videos ADD COLUMN recurring_start_date DATE')
            print("recurring_start_date Spalte hinzugefügt!")
        else:
            print("recurring_start_date Spalte existiert bereits.")

        if 'recurring_end_date' not in columns:
            cursor.execute('ALTER TABLE youtube_videos ADD COLUMN recurring_end_date DATE')
            print("recurring_end_date Spalte hinzugefügt!")
        else:
            print("recurring_end_date Spalte existiert bereits.")

        conn.commit()
        print("Migration erfolgreich abgeschlossen!")

    except Exception as e:
        print(f"Fehler: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_recurring_date_columns()
