import tmdb_api

# Test search_multi
print("Testing search_multi...")
results = tmdb_api.search_multi("Inception")

print(f"Found {len(results)} results")
for i, result in enumerate(results[:5]):
    media_type = result.get('media_type', 'unknown')
    if media_type == 'tv':
        title = result.get('name', 'N/A')
    else:
        title = result.get('title', 'N/A')

    print(f"{i+1}. {title} ({media_type})")

# Test movie details
print("\nTesting get_movie_details...")
movie_details = tmdb_api.get_movie_details(27205)  # Inception
if movie_details:
    print(f"Movie: {movie_details.get('title')}")
    print(f"Release date: {movie_details.get('release_date')}")
    print(f"Status: {movie_details.get('status')}")
else:
    print("Failed to get movie details")
