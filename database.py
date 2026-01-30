import sqlite3
from datetime import datetime

DATABASE_NAME = 'series_tracker.db'

def get_db_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create series table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS series (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tmdb_id INTEGER UNIQUE NOT NULL,
            title TEXT NOT NULL,
            poster_path TEXT,
            status TEXT,
            media_type TEXT DEFAULT 'tv',
            added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create episodes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS episodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            series_id INTEGER NOT NULL,
            season_number INTEGER NOT NULL,
            episode_number INTEGER NOT NULL,
            title TEXT,
            air_date DATE,
            watched INTEGER DEFAULT 0,
            FOREIGN KEY (series_id) REFERENCES series (id) ON DELETE CASCADE,
            UNIQUE(series_id, season_number, episode_number)
        )
    ''')

    # Create youtube_videos table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS youtube_videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            image_path TEXT NOT NULL,
            watch_date DATE,
            recurring_day INTEGER,
            recurring_start_date DATE,
            recurring_end_date DATE,
            added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Add recurring_day column if it doesn't exist (migration)
    cursor.execute("PRAGMA table_info(youtube_videos)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'recurring_day' not in columns:
        cursor.execute('ALTER TABLE youtube_videos ADD COLUMN recurring_day INTEGER')

    # Add watched column to episodes if it doesn't exist (migration)
    cursor.execute("PRAGMA table_info(episodes)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'watched' not in columns:
        cursor.execute('ALTER TABLE episodes ADD COLUMN watched INTEGER DEFAULT 0')

    # Add media_type column to series if it doesn't exist (migration)
    cursor.execute("PRAGMA table_info(series)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'media_type' not in columns:
        cursor.execute('ALTER TABLE series ADD COLUMN media_type TEXT DEFAULT "tv"')

    # Add recurring_start_date and recurring_end_date columns to youtube_videos if they don't exist (migration)
    cursor.execute("PRAGMA table_info(youtube_videos)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'recurring_start_date' not in columns:
        cursor.execute('ALTER TABLE youtube_videos ADD COLUMN recurring_start_date DATE')
    if 'recurring_end_date' not in columns:
        cursor.execute('ALTER TABLE youtube_videos ADD COLUMN recurring_end_date DATE')

    conn.commit()
    conn.close()
    print("Database initialized successfully")

def add_series(tmdb_id, title, poster_path, status, media_type='tv'):
    """Add a new series or movie to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO series (tmdb_id, title, poster_path, status, media_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (tmdb_id, title, poster_path, status, media_type))
        conn.commit()
        series_id = cursor.lastrowid
        return series_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_all_series():
    """Get all series from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM series ORDER BY title')
    series = cursor.fetchall()
    conn.close()
    return series

def delete_series(series_id):
    """Delete a series and all its episodes."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM series WHERE id = ?', (series_id,))
    conn.commit()
    conn.close()

def add_episode(series_id, season_number, episode_number, title, air_date, provider=None):
    """Add or update an episode."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO episodes
            (series_id, season_number, episode_number, title, air_date, provider)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (series_id, season_number, episode_number, title, air_date, provider))
        conn.commit()
    finally:
        conn.close()

def get_episodes_by_date_range(start_date, end_date):
    """Get all episodes within a date range with series information."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT e.*, s.title as series_title, s.poster_path, s.media_type
        FROM episodes e
        JOIN series s ON e.series_id = s.id
        WHERE e.air_date BETWEEN ? AND ?
        ORDER BY e.air_date
    ''', (start_date, end_date))
    episodes = cursor.fetchall()
    conn.close()
    return episodes

def get_series_by_id(series_id):
    """Get a specific series by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM series WHERE id = ?', (series_id,))
    series = cursor.fetchone()
    conn.close()
    return series

def get_episodes_for_series(series_id):
    """Get all episodes for a specific series."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM episodes
        WHERE series_id = ?
        ORDER BY season_number, episode_number
    ''', (series_id,))
    episodes = cursor.fetchall()
    conn.close()
    return episodes

def update_episode_date(series_id, season_number, episode_number, new_air_date):
    """Update the air date of a specific episode."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE episodes
        SET air_date = ?
        WHERE series_id = ? AND season_number = ? AND episode_number = ?
    ''', (new_air_date, series_id, season_number, episode_number))
    conn.commit()
    conn.close()

# YouTube Videos Functions
def add_youtube_video(title, image_path, watch_date=None, recurring_day=None, recurring_start_date=None, recurring_end_date=None):
    """Add a new YouTube video to the database.

    Args:
        title: Video title
        image_path: Path to local image
        watch_date: Specific date (YYYY-MM-DD) or None if recurring
        recurring_day: Day of week (0=Monday, 6=Sunday) or None if single date
        recurring_start_date: Optional start date for recurring videos
        recurring_end_date: Optional end date for recurring videos
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO youtube_videos (title, image_path, watch_date, recurring_day, recurring_start_date, recurring_end_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, image_path, watch_date, recurring_day, recurring_start_date, recurring_end_date))
        conn.commit()
        video_db_id = cursor.lastrowid
        return video_db_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_all_youtube_videos():
    """Get all YouTube videos from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM youtube_videos ORDER BY watch_date DESC')
    videos = cursor.fetchall()
    conn.close()
    return videos

def get_youtube_videos_by_date_range(start_date, end_date):
    """Get YouTube videos within a date range.

    Returns both single-date videos and recurring videos.
    Recurring videos will need to be expanded by the caller.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM youtube_videos
        WHERE watch_date BETWEEN ? AND ?
           OR recurring_day IS NOT NULL
        ORDER BY watch_date
    ''', (start_date, end_date))
    videos = cursor.fetchall()
    conn.close()
    return videos

def delete_youtube_video(video_db_id):
    """Delete a YouTube video."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM youtube_videos WHERE id = ?', (video_db_id,))
    conn.commit()
    conn.close()

def toggle_youtube_watched(video_id, watch_date=None):
    """Toggle the watched status of a YouTube video instance."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if watch_date:
            # For recurring videos or specific dates: toggle instance
            cursor.execute('''
                SELECT watched FROM youtube_instances
                WHERE youtube_video_id = ? AND watch_date = ?
            ''', (video_id, watch_date))
            result = cursor.fetchone()

            if result is None:
                # Create new instance as watched
                cursor.execute('''
                    INSERT INTO youtube_instances (youtube_video_id, watch_date, watched)
                    VALUES (?, ?, 1)
                ''', (video_id, watch_date))
            else:
                # Toggle existing instance
                new_status = 0 if result['watched'] else 1
                cursor.execute('''
                    UPDATE youtube_instances
                    SET watched = ?
                    WHERE youtube_video_id = ? AND watch_date = ?
                ''', (new_status, video_id, watch_date))
        else:
            # For non-recurring videos: toggle the video itself
            cursor.execute('''
                SELECT watched FROM youtube_videos
                WHERE id = ?
            ''', (video_id,))
            result = cursor.fetchone()

            if result is None:
                return False

            # Toggle the status
            new_status = 0 if result['watched'] else 1
            cursor.execute('''
                UPDATE youtube_videos
                SET watched = ?
                WHERE id = ?
            ''', (new_status, video_id))

        conn.commit()
        return True
    finally:
        conn.close()

def get_youtube_instance_watched(video_id, watch_date):
    """Get watched status for a specific YouTube video instance."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT watched FROM youtube_instances
        WHERE youtube_video_id = ? AND watch_date = ?
    ''', (video_id, watch_date))
    result = cursor.fetchone()
    conn.close()
    return result['watched'] if result else 0

def get_available_episodes(today_date):
    """Get all episodes (past and future) with series information, excluding movies."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT e.*, s.title as series_title, s.poster_path
        FROM episodes e
        JOIN series s ON e.series_id = s.id
        WHERE s.media_type = 'tv'
        ORDER BY s.title, e.season_number, e.episode_number
    ''')
    episodes = cursor.fetchall()
    conn.close()
    return episodes

def toggle_episode_watched(series_id, season_number, episode_number):
    """Toggle the watched status of an episode."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Get current watched status
        cursor.execute('''
            SELECT watched FROM episodes
            WHERE series_id = ? AND season_number = ? AND episode_number = ?
        ''', (series_id, season_number, episode_number))
        result = cursor.fetchone()

        if result is None:
            return False

        # Toggle the status
        new_status = 0 if result['watched'] else 1
        cursor.execute('''
            UPDATE episodes
            SET watched = ?
            WHERE series_id = ? AND season_number = ? AND episode_number = ?
        ''', (new_status, series_id, season_number, episode_number))
        conn.commit()
        return True
    finally:
        conn.close()

def update_movie_date(series_id, new_date):
    """Update the air date of a movie (for manual date setting)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE episodes
            SET air_date = ?
            WHERE series_id = ?
        ''', (new_date, series_id))
        conn.commit()
        return True
    finally:
        conn.close()

def get_movie_date(series_id):
    """Get the current air date of a movie."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT air_date FROM episodes
        WHERE series_id = ?
        LIMIT 1
    ''', (series_id,))
    result = cursor.fetchone()
    conn.close()
    return result['air_date'] if result else None

if __name__ == '__main__':
    init_db()
