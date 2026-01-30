"""
Migration script to update youtube_videos table structure without losing data.
This script migrates from URL-based to local image-based YouTube videos.
"""
import sqlite3
import os

DATABASE_NAME = 'series_tracker.db'

def migrate_youtube_table():
    """Migrate youtube_videos table to new structure."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    # Check if old table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='youtube_videos'")
    table_exists = cursor.fetchone()

    if table_exists:
        # Check current structure
        cursor.execute("PRAGMA table_info(youtube_videos)")
        columns = [col[1] for col in cursor.fetchall()]

        if 'video_id' in columns:
            print("Old youtube_videos structure detected. Creating new table...")

            # Rename old table
            cursor.execute("ALTER TABLE youtube_videos RENAME TO youtube_videos_old")

            # Create new table with updated structure
            cursor.execute('''
                CREATE TABLE youtube_videos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    image_path TEXT NOT NULL,
                    watch_date DATE,
                    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            print("New youtube_videos table created.")
            print("Old data preserved in youtube_videos_old table.")
            print("You can manually migrate data if needed or drop the old table with:")
            print("  DROP TABLE youtube_videos_old;")
        else:
            print("youtube_videos table already has new structure.")
    else:
        # Create new table if it doesn't exist
        print("Creating new youtube_videos table...")
        cursor.execute('''
            CREATE TABLE youtube_videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                image_path TEXT NOT NULL,
                watch_date DATE,
                added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("New youtube_videos table created.")

    conn.commit()
    conn.close()
    print("\nMigration completed successfully!")

if __name__ == '__main__':
    migrate_youtube_table()
