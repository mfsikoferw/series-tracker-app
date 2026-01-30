from flask import Flask, render_template, request, jsonify, redirect, url_for
from datetime import datetime, timedelta
import calendar
import database
import tmdb_api
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Configure upload folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max file size

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize database on startup
database.init_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page with series list and calendar."""
    return render_template('index.html')

@app.route('/api/search', methods=['GET'])
def search():
    """Search for TV series and movies using TMDB API."""
    query = request.args.get('query', '')
    if not query:
        return jsonify({'error': 'No query provided'}), 400

    results = tmdb_api.search_multi(query)

    # Format results for frontend
    formatted_results = []
    for result in results[:20]:  # Limit to 20 results (10 series + 10 movies)
        media_type = result.get('media_type', 'tv')
        title = result.get('name') if media_type == 'tv' else result.get('title')
        date = result.get('first_air_date') if media_type == 'tv' else result.get('release_date')

        formatted_results.append({
            'tmdb_id': result.get('id'),
            'title': title,
            'overview': result.get('overview'),
            'poster_path': tmdb_api.get_poster_url(result.get('poster_path')),
            'first_air_date': date,
            'media_type': media_type
        })

    return jsonify(formatted_results)

@app.route('/api/series', methods=['GET'])
def get_series():
    """Get all tracked series."""
    series = database.get_all_series()
    series_list = []
    for s in series:
        series_list.append({
            'id': s['id'],
            'tmdb_id': s['tmdb_id'],
            'title': s['title'],
            'poster_path': tmdb_api.get_poster_url(s['poster_path']),
            'status': s['status'],
            'media_type': s['media_type'] if s['media_type'] else 'tv'
        })
    return jsonify(series_list)

@app.route('/api/series', methods=['POST'])
def add_series():
    """Add a new series or movie to track."""
    data = request.json
    tmdb_id = data.get('tmdb_id')
    media_type = data.get('media_type', 'tv')
    movie_date = data.get('movie_date')  # Get date for movies
    movie_provider = data.get('movie_provider')  # Get provider for movies

    if not tmdb_id:
        return jsonify({'error': 'TMDB ID required'}), 400

    # Get details from TMDB based on media type
    if media_type == 'movie':
        details = tmdb_api.get_movie_details(tmdb_id)
        if not details:
            return jsonify({'error': 'Movie not found'}), 404

        # Add movie to database
        series_id = database.add_series(
            tmdb_id=tmdb_id,
            title=details.get('title'),
            poster_path=details.get('poster_path'),
            status=details.get('status', 'Released'),
            media_type='movie'
        )

        if not series_id:
            return jsonify({'error': 'Movie already exists'}), 409

        # Add movie as single "episode" with user-provided date and provider
        database.add_episode(
            series_id=series_id,
            season_number=1,
            episode_number=1,
            title=details.get('title'),
            air_date=movie_date,  # Use user-provided date
            provider=movie_provider  # Use user-provided provider
        )

        return jsonify({
            'success': True,
            'series_id': series_id,
            'episodes_added': 1 if movie_date else 0
        })
    else:
        # Handle TV series
        series_details = tmdb_api.get_series_details(tmdb_id)
        if not series_details:
            return jsonify({'error': 'Series not found'}), 404

        # Add series to database
        series_id = database.add_series(
            tmdb_id=tmdb_id,
            title=series_details.get('name'),
            poster_path=series_details.get('poster_path'),
            status=series_details.get('status'),
            media_type='tv'
        )

        if not series_id:
            return jsonify({'error': 'Series already exists'}), 409

        # Get and add upcoming episodes
        upcoming_episodes = tmdb_api.get_upcoming_episodes(tmdb_id, limit=50)
        for episode in upcoming_episodes:
            database.add_episode(
                series_id=series_id,
                season_number=episode['season_number'],
                episode_number=episode['episode_number'],
                title=episode['title'],
                air_date=episode['air_date']
            )

        return jsonify({
            'success': True,
            'series_id': series_id,
            'episodes_added': len(upcoming_episodes)
        })

@app.route('/api/series/<int:series_id>', methods=['DELETE'])
def remove_series(series_id):
    """Remove a series from tracking."""
    database.delete_series(series_id)
    return jsonify({'success': True})

@app.route('/api/series/<int:series_id>/refresh', methods=['POST'])
def refresh_series(series_id):
    """Refresh episodes for a specific series."""
    series = database.get_series_by_id(series_id)
    if not series:
        return jsonify({'error': 'Series not found'}), 404

    # Get upcoming episodes from TMDB
    upcoming_episodes = tmdb_api.get_upcoming_episodes(series['tmdb_id'], limit=50)

    # Update episodes in database
    for episode in upcoming_episodes:
        database.add_episode(
            series_id=series_id,
            season_number=episode['season_number'],
            episode_number=episode['episode_number'],
            title=episode['title'],
            air_date=episode['air_date']
        )

    return jsonify({
        'success': True,
        'episodes_updated': len(upcoming_episodes)
    })

@app.route('/api/calendar', methods=['GET'])
def get_calendar():
    """Get calendar data for a specific month."""
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)

    if not year or not month:
        now = datetime.now()
        year = now.year
        month = now.month

    # Get first and last day of the month
    first_day = datetime(year, month, 1)
    if month == 12:
        last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = datetime(year, month + 1, 1) - timedelta(days=1)

    # Get episodes for this month
    episodes = database.get_episodes_by_date_range(
        first_day.strftime('%Y-%m-%d'),
        last_day.strftime('%Y-%m-%d')
    )

    # Get YouTube videos for this month
    youtube_videos = database.get_youtube_videos_by_date_range(
        first_day.strftime('%Y-%m-%d'),
        last_day.strftime('%Y-%m-%d')
    )

    # Group episodes and YouTube videos by date
    calendar_data = {}

    # Add episodes
    for episode in episodes:
        air_date = episode['air_date']
        if air_date not in calendar_data:
            calendar_data[air_date] = []

        calendar_data[air_date].append({
            'type': 'series',
            'series_id': episode['series_id'],
            'series_title': episode['series_title'],
            'episode_title': episode['title'],
            'season': episode['season_number'],
            'episode': episode['episode_number'],
            'poster_path': tmdb_api.get_poster_url(episode['poster_path']),
            'watched': episode['watched'],
            'media_type': episode['media_type'] if episode['media_type'] else 'tv'
        })

    # Add YouTube videos
    for video in youtube_videos:
        # Handle recurring videos
        if video['recurring_day'] is not None:
            # Determine the date range for this recurring video
            start_date = first_day
            end_date = last_day

            # Apply recurring_start_date if specified
            if video['recurring_start_date']:
                recurring_start = datetime.strptime(video['recurring_start_date'], '%Y-%m-%d')
                if recurring_start > start_date:
                    start_date = recurring_start

            # Apply recurring_end_date if specified
            if video['recurring_end_date']:
                recurring_end = datetime.strptime(video['recurring_end_date'], '%Y-%m-%d')
                if recurring_end < end_date:
                    end_date = recurring_end

            # Add to all matching days in the date range
            current_date = start_date
            while current_date <= end_date:
                # weekday() returns 0=Monday, 6=Sunday
                if current_date.weekday() == video['recurring_day']:
                    date_str = current_date.strftime('%Y-%m-%d')
                    if date_str not in calendar_data:
                        calendar_data[date_str] = []

                    # Check instance-specific watched status
                    instance_watched = database.get_youtube_instance_watched(video['id'], date_str)

                    calendar_data[date_str].append({
                        'type': 'youtube',
                        'id': video['id'],
                        'title': video['title'],
                        'image_path': video['image_path'],
                        'watched': instance_watched,
                        'watch_date': date_str  # Include date for toggling
                    })

                current_date += timedelta(days=1)
        # Handle single-date videos
        elif video['watch_date']:
            watch_date = video['watch_date']
            if watch_date not in calendar_data:
                calendar_data[watch_date] = []

            # For single-date videos, use the video's watched status
            calendar_data[watch_date].append({
                'type': 'youtube',
                'id': video['id'],
                'title': video['title'],
                'image_path': video['image_path'],
                'watched': video['watched'],
                'watch_date': None  # No date needed for single-date videos
            })

    return jsonify({
        'year': year,
        'month': month,
        'calendar_data': calendar_data
    })

@app.route('/api/adjust-dates', methods=['POST'])
def adjust_dates():
    """Adjust all episode dates for a series by a number of days."""
    data = request.json
    series_id = data.get('series_id')
    days_offset = data.get('days_offset', 0)

    if not series_id:
        return jsonify({'error': 'Series ID required'}), 400

    if days_offset == 0:
        return jsonify({'error': 'Days offset must be non-zero'}), 400

    # Get all episodes for this series
    episodes = database.get_episodes_for_series(series_id)

    # Update each episode
    for episode in episodes:
        current_date = datetime.strptime(episode['air_date'], '%Y-%m-%d')
        new_date = current_date + timedelta(days=days_offset)

        database.update_episode_date(
            series_id=series_id,
            season_number=episode['season_number'],
            episode_number=episode['episode_number'],
            new_air_date=new_date.strftime('%Y-%m-%d')
        )

    return jsonify({
        'success': True,
        'episodes_updated': len(episodes),
        'days_offset': days_offset
    })

@app.route('/api/youtube', methods=['GET'])
def get_youtube_videos():
    """Get all YouTube videos."""
    videos = database.get_all_youtube_videos()
    videos_list = []
    for v in videos:
        videos_list.append({
            'id': v['id'],
            'title': v['title'],
            'image_path': v['image_path'],
            'watch_date': v['watch_date'],
            'recurring_day': v['recurring_day'],
            'recurring_start_date': v['recurring_start_date'] if v['recurring_start_date'] else None,
            'recurring_end_date': v['recurring_end_date'] if v['recurring_end_date'] else None
        })
    return jsonify(videos_list)

@app.route('/api/youtube', methods=['POST'])
def add_youtube_video():
    """Add a YouTube video with image and either a single date or recurring day."""
    if 'image' not in request.files:
        return jsonify({'error': 'No image file'}), 400

    file = request.files['image']
    title = request.form.get('title', '').strip()
    watch_date = request.form.get('watch_date', '').strip()
    recurring_day = request.form.get('recurring_day', '').strip()
    recurring_start_date = request.form.get('recurring_start_date', '').strip()
    recurring_end_date = request.form.get('recurring_end_date', '').strip()

    if not title:
        return jsonify({'error': 'Title required'}), 400

    # Either watch_date or recurring_day must be provided
    if not watch_date and not recurring_day:
        return jsonify({'error': 'Either watch date or recurring day required'}), 400

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = secure_filename(f"{timestamp}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Save relative path for serving
        image_path = f"/static/uploads/{filename}"

        # Add to database
        video_db_id = database.add_youtube_video(
            title=title,
            image_path=image_path,
            watch_date=watch_date if watch_date else None,
            recurring_day=int(recurring_day) if recurring_day else None,
            recurring_start_date=recurring_start_date if recurring_start_date else None,
            recurring_end_date=recurring_end_date if recurring_end_date else None
        )

        if not video_db_id:
            return jsonify({'error': 'Could not add video'}), 500

        return jsonify({
            'success': True,
            'video_id': video_db_id
        })
    else:
        return jsonify({'error': 'Invalid file type. Only PNG, JPG, JPEG allowed'}), 400

@app.route('/api/youtube/<int:video_id>', methods=['DELETE'])
def remove_youtube_video(video_id):
    """Remove a YouTube video."""
    database.delete_youtube_video(video_id)
    return jsonify({'success': True})

@app.route('/api/youtube/<int:video_id>/toggle', methods=['POST'])
def toggle_youtube_watched_status(video_id):
    """Toggle watched status for a YouTube video instance."""
    data = request.json or {}
    watch_date = data.get('watch_date')

    success = database.toggle_youtube_watched(video_id, watch_date)
    if success:
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'Could not update watched status'}), 500

@app.route('/api/watchlist', methods=['GET'])
def get_watchlist():
    """Get all available episodes from tracked series that are ready to watch."""
    today = datetime.now().strftime('%Y-%m-%d')
    episodes = database.get_available_episodes(today)

    watchlist = []
    for episode in episodes:
        watchlist.append({
            'series_id': episode['series_id'],
            'season_number': episode['season_number'],
            'episode_number': episode['episode_number'],
            'series_title': episode['series_title'],
            'episode_title': episode['title'],
            'air_date': episode['air_date'],
            'poster_path': tmdb_api.get_poster_url(episode['poster_path']),
            'watched': episode['watched']
        })

    return jsonify(watchlist)

@app.route('/api/watchlist/toggle', methods=['POST'])
def toggle_watched():
    """Toggle watched status for an episode."""
    data = request.json
    series_id = data.get('series_id')
    season_number = data.get('season_number')
    episode_number = data.get('episode_number')

    if not all([series_id, season_number is not None, episode_number is not None]):
        return jsonify({'error': 'Missing required fields'}), 400

    success = database.toggle_episode_watched(series_id, season_number, episode_number)

    if success:
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'Could not update watched status'}), 500

@app.route('/api/movies/<int:series_id>/date', methods=['GET'])
def get_movie_date(series_id):
    """Get the current date for a movie."""
    date = database.get_movie_date(series_id)
    if date:
        return jsonify({'date': date})
    else:
        return jsonify({'date': None})

@app.route('/api/movies/<int:series_id>/date', methods=['POST'])
def update_movie_date(series_id):
    """Update the date for a movie."""
    data = request.json
    new_date = data.get('date')

    if not new_date:
        return jsonify({'error': 'Date required'}), 400

    success = database.update_movie_date(series_id, new_date)

    if success:
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'Could not update movie date'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
