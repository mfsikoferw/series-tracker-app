import requests
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

TMDB_API_KEY = os.getenv('TMDB_API_KEY')
TMDB_BASE_URL = 'https://api.themoviedb.org/3'
TMDB_IMAGE_BASE_URL = 'https://image.tmdb.org/t/p/w500'

def search_series(query):
    """Search for TV series by title."""
    url = f"{TMDB_BASE_URL}/search/tv"
    params = {
        'api_key': TMDB_API_KEY,
        'query': query,
        'language': 'de-DE'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get('results', [])
    except requests.RequestException as e:
        print(f"Error searching series: {e}")
        return []

def search_movies(query):
    """Search for movies by title."""
    url = f"{TMDB_BASE_URL}/search/movie"
    params = {
        'api_key': TMDB_API_KEY,
        'query': query,
        'language': 'de-DE'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get('results', [])
    except requests.RequestException as e:
        print(f"Error searching movies: {e}")
        return []

def search_multi(query):
    """Search for both TV series and movies, sorted by popularity."""
    series_results = search_series(query)
    movie_results = search_movies(query)

    # Add media_type to distinguish between series and movies
    for item in series_results:
        item['media_type'] = 'tv'
    for item in movie_results:
        item['media_type'] = 'movie'

    # Combine and sort by popularity to ensure movies appear
    all_results = series_results + movie_results
    all_results.sort(key=lambda x: x.get('popularity', 0), reverse=True)

    return all_results

def get_series_details(tmdb_id):
    """Get detailed information about a TV series."""
    url = f"{TMDB_BASE_URL}/tv/{tmdb_id}"
    params = {
        'api_key': TMDB_API_KEY,
        'language': 'de-DE'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error getting series details: {e}")
        return None

def get_movie_details(tmdb_id):
    """Get detailed information about a movie."""
    url = f"{TMDB_BASE_URL}/movie/{tmdb_id}"
    params = {
        'api_key': TMDB_API_KEY,
        'language': 'de-DE'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error getting movie details: {e}")
        return None

def get_season_details(tmdb_id, season_number):
    """Get details about a specific season including all episodes."""
    url = f"{TMDB_BASE_URL}/tv/{tmdb_id}/season/{season_number}"
    params = {
        'api_key': TMDB_API_KEY,
        'language': 'de-DE'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error getting season details: {e}")
        return None

def get_all_episodes(tmdb_id, auto_calculate_weekly=True, germany_offset=False):
    """Get all episodes for a series across all seasons.

    Args:
        tmdb_id: TMDB series ID
        auto_calculate_weekly: If True, automatically calculate weekly release dates
                               when all episodes have the same air date
        germany_offset: If True, add +1 day to all dates (US → Germany timezone shift)
    """
    episodes = []
    series_details = get_series_details(tmdb_id)

    if not series_details:
        return episodes

    number_of_seasons = series_details.get('number_of_seasons', 0)

    for season_num in range(1, number_of_seasons + 1):
        season_data = get_season_details(tmdb_id, season_num)
        if season_data and 'episodes' in season_data:
            for episode in season_data['episodes']:
                episodes.append({
                    'season_number': season_num,
                    'episode_number': episode.get('episode_number'),
                    'title': episode.get('name'),
                    'air_date': episode.get('air_date')
                })

    # Check if auto-calculate is needed
    if auto_calculate_weekly and episodes:
        # Get all unique air dates
        air_dates = [ep['air_date'] for ep in episodes if ep['air_date']]
        unique_dates = set(air_dates)

        # If all episodes have the same date and there are multiple episodes,
        # calculate smart release pattern
        if len(unique_dates) == 1 and len(episodes) > 1:
            base_date_str = list(unique_dates)[0]
            try:
                base_date = datetime.strptime(base_date_str, '%Y-%m-%d').date()

                # Detect release pattern based on episode count
                # For 8 episodes on same date: likely 2 per week for 4 weeks
                # For other counts: default to 1 per week
                total_episodes = len(episodes)

                if total_episodes == 8:
                    # 2 episodes per week (common for streaming services)
                    week = 0
                    for i, episode in enumerate(episodes):
                        # Episodes 0,1 = week 0; 2,3 = week 1, etc.
                        week = i // 2
                        new_date = base_date + timedelta(weeks=week)
                        episode['air_date'] = new_date.strftime('%Y-%m-%d')
                else:
                    # Default: 1 episode per week
                    for i, episode in enumerate(episodes):
                        new_date = base_date + timedelta(weeks=i)
                        episode['air_date'] = new_date.strftime('%Y-%m-%d')

            except ValueError:
                pass  # Keep original dates if parsing fails

    # Apply Germany timezone offset if requested
    if germany_offset and episodes:
        for episode in episodes:
            if episode['air_date']:
                try:
                    old_date = datetime.strptime(episode['air_date'], '%Y-%m-%d').date()
                    new_date = old_date + timedelta(days=1)
                    episode['air_date'] = new_date.strftime('%Y-%m-%d')
                except ValueError:
                    pass  # Keep original date if parsing fails

    return episodes

def get_upcoming_episodes(tmdb_id, limit=10):
    """Get upcoming and recent episodes for a series."""
    all_episodes = get_all_episodes(tmdb_id)
    today = datetime.now().date()
    # Include episodes from the last 30 days to catch recent releases
    month_ago = today - timedelta(days=30)

    upcoming = []
    for episode in all_episodes:
        if episode['air_date']:
            try:
                air_date = datetime.strptime(episode['air_date'], '%Y-%m-%d').date()
                # Include episodes from last month onwards
                if air_date >= month_ago:
                    upcoming.append(episode)
            except ValueError:
                continue

    # Sort by air date and limit results
    upcoming.sort(key=lambda x: x['air_date'])
    return upcoming[:limit]

def get_poster_url(poster_path):
    """Get the full URL for a poster image."""
    if poster_path:
        return f"{TMDB_IMAGE_BASE_URL}{poster_path}"
    return None

if __name__ == '__main__':
    # Test the API
    results = search_series('Breaking Bad')
    if results:
        print(f"Found {len(results)} results")
        print(f"First result: {results[0].get('name')}")
