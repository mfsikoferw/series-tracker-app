"""YouTube API integration for video metadata."""
import re
import requests
from urllib.parse import urlparse, parse_qs

def extract_video_id(url):
    """Extract YouTube video ID from URL."""
    # Handle different YouTube URL formats
    # https://www.youtube.com/watch?v=VIDEO_ID
    # https://youtu.be/VIDEO_ID
    # https://www.youtube.com/embed/VIDEO_ID

    parsed_url = urlparse(url)

    if parsed_url.hostname in ('www.youtube.com', 'youtube.com', 'm.youtube.com'):
        if parsed_url.path == '/watch':
            query = parse_qs(parsed_url.query)
            return query.get('v', [None])[0]
        elif parsed_url.path.startswith('/embed/'):
            return parsed_url.path.split('/')[2]
    elif parsed_url.hostname in ('youtu.be',):
        return parsed_url.path[1:]

    # Try regex as fallback
    pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
    match = re.search(pattern, url)
    if match:
        return match.group(1)

    return None

def get_video_info(video_id):
    """Get video metadata from YouTube (without API key using oEmbed)."""
    try:
        # Use YouTube oEmbed endpoint (no API key needed)
        oembed_url = f'https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json'
        response = requests.get(oembed_url, timeout=5)

        if response.status_code == 200:
            data = response.json()

            # Get thumbnail URL (high quality)
            thumbnail_url = f'https://i.ytimg.com/vi/{video_id}/hqdefault.jpg'

            return {
                'video_id': video_id,
                'title': data.get('title', 'Unknown Title'),
                'thumbnail_url': thumbnail_url,
                'channel_title': data.get('author_name', 'Unknown Channel'),
                'duration': 'N/A'  # oEmbed doesn't provide duration
            }
        else:
            return None
    except Exception as e:
        print(f"Error fetching video info: {e}")
        return None

def validate_youtube_url(url):
    """Validate if URL is a valid YouTube URL."""
    video_id = extract_video_id(url)
    return video_id is not None
