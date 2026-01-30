// Global state
let currentYear = new Date().getFullYear();
let currentMonth = new Date().getMonth() + 1;
let allSeries = [];
let expandedSeriesIds = new Set(); // Track which series are expanded
let isDefaultView = true; // Track if we're in default 14-day view

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    loadSeries();
    loadMovies();
    loadYoutubeVideos();
    loadCalendar();
    loadWatchlist();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    document.getElementById('searchBtn').addEventListener('click', searchSeries);
    document.getElementById('searchInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') searchSeries();
    });

    document.getElementById('prevMonth').addEventListener('click', () => {
        changeMonth(-1);
    });
    document.getElementById('nextMonth').addEventListener('click', () => {
        changeMonth(1);
    });

    // Correction panel toggle
    document.getElementById('toggleCorrectionBtn').addEventListener('click', () => {
        const panel = document.getElementById('correctionPanel');
        panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
    });

    // Series list toggle
    document.getElementById('toggleSeriesBtn').addEventListener('click', () => {
        const container = document.getElementById('seriesListContainer');
        container.classList.toggle('expanded');
    });

    // Movies list toggle
    document.getElementById('toggleMoviesBtn').addEventListener('click', () => {
        const container = document.getElementById('moviesListContainer');
        container.classList.toggle('expanded');
    });

    // Correction buttons
    document.getElementById('minusDayBtn').addEventListener('click', () => {
        adjustSeriesDates(-1);
    });
    document.getElementById('plusDayBtn').addEventListener('click', () => {
        adjustSeriesDates(1);
    });

    // YouTube list toggle
    document.getElementById('toggleYoutubeBtn').addEventListener('click', () => {
        const container = document.getElementById('youtubeListContainer');
        container.classList.toggle('expanded');
    });

    // Tab switching
    document.getElementById('seriesTabBtn').addEventListener('click', () => {
        switchTab('series');
    });
    document.getElementById('youtubeTabBtn').addEventListener('click', () => {
        switchTab('youtube');
    });

    // YouTube form submit
    document.getElementById('youtubeForm').addEventListener('submit', (e) => {
        e.preventDefault();
        addYoutubeVideo();
    });

    // Date type radio buttons
    const dateTypeRadios = document.querySelectorAll('input[name="dateType"]');
    dateTypeRadios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            const dateInput = document.getElementById('youtubeDate');
            const recurringSelect = document.getElementById('youtubeRecurringDay');
            const recurringDateRange = document.getElementById('recurringDateRange');

            if (e.target.value === 'single') {
                dateInput.style.display = 'block';
                dateInput.required = true;
                recurringSelect.style.display = 'none';
                recurringSelect.required = false;
                recurringDateRange.style.display = 'none';
            } else {
                dateInput.style.display = 'none';
                dateInput.required = false;
                recurringSelect.style.display = 'block';
                recurringSelect.required = true;
                recurringDateRange.style.display = 'block';
            }
        });
    });

    // Watchlist toggle
    document.getElementById('toggleWatchlistBtn').addEventListener('click', () => {
        const container = document.getElementById('watchlistContainer');
        container.classList.toggle('expanded');
    });
}

// Switch between series and youtube tabs
function switchTab(tab) {
    const seriesBtn = document.getElementById('seriesTabBtn');
    const youtubeBtn = document.getElementById('youtubeTabBtn');
    const seriesPanel = document.getElementById('seriesSearchPanel');
    const youtubePanel = document.getElementById('youtubeSearchPanel');

    if (tab === 'series') {
        seriesBtn.classList.add('active');
        youtubeBtn.classList.remove('active');
        seriesPanel.style.display = 'block';
        youtubePanel.style.display = 'none';
    } else {
        youtubeBtn.classList.add('active');
        seriesBtn.classList.remove('active');
        youtubePanel.style.display = 'block';
        seriesPanel.style.display = 'none';
    }
}

// Search for series
async function searchSeries() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) return;

    const resultsDiv = document.getElementById('searchResults');
    resultsDiv.innerHTML = '<div class="loading">Suche läuft...</div>';

    try {
        const response = await fetch(`/api/search?query=${encodeURIComponent(query)}`);
        const results = await response.json();

        if (results.length === 0) {
            resultsDiv.innerHTML = '<div class="empty-state"><p>Keine Serien gefunden</p></div>';
            return;
        }

        resultsDiv.innerHTML = '';
        results.forEach(series => {
            const item = createSearchResultItem(series);
            resultsDiv.appendChild(item);
        });
    } catch (error) {
        console.error('Search error:', error);
        resultsDiv.innerHTML = '<div class="empty-state"><p>Fehler bei der Suche</p></div>';
    }
}

// Create search result item
function createSearchResultItem(item) {
    const div = document.createElement('div');
    div.className = 'search-result-item';
    const mediaType = item.media_type || 'tv';

    const posterUrl = item.poster_path || 'https://via.placeholder.com/80x120?text=No+Image';
    const typeLabel = mediaType === 'movie' ? '🎬 Film' : '📺 Serie';

    div.innerHTML = `
        <img src="${posterUrl}" alt="${item.title}">
        <div class="search-result-info">
            <h3>${item.title} <span style="font-size: 0.8em; color: #667eea;">${typeLabel}</span></h3>
            <p>${item.overview || 'Keine Beschreibung verfügbar'}</p>
            ${item.first_air_date ? `<small>${item.first_air_date}</small>` : ''}
        </div>
    `;

    // For movies, show date input on click
    if (mediaType === 'movie') {
        div.onclick = () => showMovieDateInput(item.tmdb_id, item.title, posterUrl);
    } else {
        div.onclick = () => addSeries(item.tmdb_id, mediaType);
    }

    return div;
}

// Show date input for movie
function showMovieDateInput(tmdbId, title, posterUrl) {
    const resultsDiv = document.getElementById('searchResults');
    resultsDiv.innerHTML = `
        <div class="movie-date-input">
            <img src="${posterUrl}" alt="${title}">
            <div class="movie-date-info">
                <h3>${title}</h3>
                <p>Wann möchtest du diesen Film schauen?</p>
                <input type="date" id="movieDate" required>

                <p style="margin-top: 15px; margin-bottom: 10px;">Streaming-Anbieter:</p>
                <div class="streaming-providers">
                    <label class="provider-option">
                        <input type="radio" name="provider" value="Apple TV+" required>
                        <span class="provider-badge">
                            <img src="/static/images/providers/appletv.jpg" alt="Apple TV+">
                        </span>
                    </label>
                    <label class="provider-option">
                        <input type="radio" name="provider" value="Disney+">
                        <span class="provider-badge">
                            <img src="/static/images/providers/disney.png" alt="Disney+">
                        </span>
                    </label>
                    <label class="provider-option">
                        <input type="radio" name="provider" value="Netflix">
                        <span class="provider-badge">
                            <img src="/static/images/providers/netflix.png" alt="Netflix">
                        </span>
                    </label>
                    <label class="provider-option">
                        <input type="radio" name="provider" value="Prime Video">
                        <span class="provider-badge">
                            <img src="/static/images/providers/prime.jpg" alt="Prime Video">
                        </span>
                    </label>
                    <label class="provider-option">
                        <input type="radio" name="provider" value="HBO Max">
                        <span class="provider-badge">
                            <img src="/static/images/providers/hbomax.jpg" alt="HBO Max">
                        </span>
                    </label>
                </div>

                <div class="movie-date-buttons">
                    <button onclick="addMovieWithDate(${tmdbId})">Hinzufügen</button>
                    <button onclick="searchSeries()" class="cancel-btn">Abbrechen</button>
                </div>
            </div>
        </div>
    `;
}

// Add movie with date
async function addMovieWithDate(tmdbId) {
    const dateInput = document.getElementById('movieDate');
    const date = dateInput.value;

    if (!date) {
        alert('Bitte wähle ein Datum aus.');
        return;
    }

    const providerInput = document.querySelector('input[name="provider"]:checked');
    if (!providerInput) {
        alert('Bitte wähle einen Streaming-Anbieter aus.');
        return;
    }

    const provider = providerInput.value;
    await addSeries(tmdbId, 'movie', date, provider);
}

// Add series to tracking
async function addSeries(tmdbId, mediaType = 'tv', movieDate = null, movieProvider = null) {
    try {
        const response = await fetch('/api/series', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                tmdb_id: tmdbId,
                media_type: mediaType,
                movie_date: movieDate,
                movie_provider: movieProvider
            })
        });

        const result = await response.json();

        if (response.ok) {
            const itemType = mediaType === 'movie' ? 'Film' : 'Serie';
            if (mediaType === 'movie') {
                alert(`${itemType} hinzugefügt!`);
            } else {
                alert(`${itemType} hinzugefügt! ${result.episodes_added} kommende Episoden gefunden.`);
            }
            document.getElementById('searchInput').value = '';
            document.getElementById('searchResults').innerHTML = '';
            loadSeries();
            loadMovies();
            loadCalendar();
            loadWatchlist();
        } else {
            alert(result.error || `Fehler beim Hinzufügen des ${mediaType === 'movie' ? 'Films' : 'der Serie'}`);
        }
    } catch (error) {
        console.error('Add series error:', error);
        alert(`Fehler beim Hinzufügen des ${mediaType === 'movie' ? 'Films' : 'der Serie'}`);
    }
}

// Load all tracked series
async function loadSeries() {
    const seriesDiv = document.getElementById('seriesList');
    const selectElement = document.getElementById('correctionSeriesSelect');
    seriesDiv.innerHTML = '<div class="loading">Lade Serien...</div>';

    try {
        const response = await fetch('/api/series');
        const allItems = await response.json();
        allSeries = allItems;

        // Filter only TV series (not movies)
        const series = allItems.filter(s => s.media_type !== 'movie');

        if (series.length === 0) {
            seriesDiv.innerHTML = '<div class="empty-state"><p>Noch keine Serien hinzugefügt</p></div>';
            selectElement.innerHTML = '<option value="">Keine Serien verfügbar</option>';
            return;
        }

        seriesDiv.innerHTML = '';
        series.forEach(s => {
            const item = createSeriesItem(s);
            seriesDiv.appendChild(item);
        });

        // Update correction dropdown
        selectElement.innerHTML = '<option value="">Serie auswählen...</option>';
        series.forEach(s => {
            const option = document.createElement('option');
            option.value = s.id;
            option.textContent = s.title;
            selectElement.appendChild(option);
        });
    } catch (error) {
        console.error('Load series error:', error);
        seriesDiv.innerHTML = '<div class="empty-state"><p>Fehler beim Laden der Serien</p></div>';
    }
}

// Load all tracked movies
async function loadMovies() {
    const moviesDiv = document.getElementById('moviesList');
    moviesDiv.innerHTML = '<div class="loading">Lade Filme...</div>';

    try {
        const response = await fetch('/api/series');
        const allItems = await response.json();

        // Filter only movies
        const movies = allItems.filter(s => s.media_type === 'movie');

        if (movies.length === 0) {
            moviesDiv.innerHTML = '<div class="empty-state"><p>Noch keine Filme hinzugefügt</p></div>';
            return;
        }

        moviesDiv.innerHTML = '';
        movies.forEach(m => {
            const item = createSeriesItem(m);
            moviesDiv.appendChild(item);
        });
    } catch (error) {
        console.error('Load movies error:', error);
        moviesDiv.innerHTML = '<div class="empty-state"><p>Fehler beim Laden der Filme</p></div>';
    }
}

// Create series item
function createSeriesItem(series) {
    const div = document.createElement('div');
    div.className = 'series-item';

    const posterUrl = series.poster_path || 'https://via.placeholder.com/200x300?text=No+Image';
    const isMovie = series.media_type === 'movie';

    if (isMovie) {
        // Movies: only show cover image
        div.innerHTML = `
            <img src="${posterUrl}" alt="${series.title}">
        `;
    } else {
        // TV Series: show cover with buttons
        div.innerHTML = `
            <img src="${posterUrl}" alt="${series.title}">
            <div class="series-item-info">
                <div class="series-actions">
                    <button class="btn-refresh" onclick="refreshSeries(${series.id})">Aktualisieren</button>
                </div>
            </div>
        `;
    }

    return div;
}

// Refresh series episodes
async function refreshSeries(seriesId) {
    try {
        const response = await fetch(`/api/series/${seriesId}/refresh`, {
            method: 'POST'
        });

        const result = await response.json();

        if (response.ok) {
            alert(`${result.episodes_updated} Episoden aktualisiert`);
            loadCalendar();
        } else {
            alert('Fehler beim Aktualisieren');
        }
    } catch (error) {
        console.error('Refresh error:', error);
        alert('Fehler beim Aktualisieren');
    }
}

// Delete series
async function deleteSeries(seriesId) {
    if (!confirm('Serie wirklich löschen?')) return;

    try {
        const response = await fetch(`/api/series/${seriesId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadSeries();
            loadMovies();
            loadCalendar();
        } else {
            alert('Fehler beim Löschen');
        }
    } catch (error) {
        console.error('Delete error:', error);
        alert('Fehler beim Löschen');
    }
}

// Load current date for a movie
async function loadMovieDate(seriesId) {
    try {
        const response = await fetch(`/api/movies/${seriesId}/date`);
        const data = await response.json();
        const dateInput = document.getElementById(`movieDate_${seriesId}`);
        if (dateInput && data.date) {
            dateInput.value = data.date;
        }
    } catch (error) {
        console.error('Load movie date error:', error);
    }
}

// Set date for a movie
async function setMovieDate(seriesId) {
    const dateInput = document.getElementById(`movieDate_${seriesId}`);
    const newDate = dateInput.value;

    if (!newDate) {
        alert('Bitte wähle ein Datum');
        return;
    }

    try {
        const response = await fetch(`/api/movies/${seriesId}/date`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                date: newDate
            })
        });

        if (response.ok) {
            alert('Datum gesetzt!');
            loadCalendar();
        } else {
            alert('Fehler beim Setzen des Datums');
        }
    } catch (error) {
        console.error('Set movie date error:', error);
        alert('Fehler beim Setzen des Datums');
    }
}

// Load calendar for current month
async function loadCalendar(preserveScroll = false) {
    // Save scroll position if needed
    const scrollY = preserveScroll ? window.scrollY : null;

    const calendarDiv = document.getElementById('calendar');
    const titleElement = document.getElementById('calendarTitle');

    const monthNames = [
        'Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
        'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'
    ];

    const today = new Date();

    calendarDiv.innerHTML = '<div class="loading">Lade Kalender...</div>';

    try {
        if (isDefaultView) {
            // Default view: Show next 14 days starting from today
            titleElement.textContent = 'Nächste 14 Tage';

            // Fetch calendar data for current month and next month
            const response = await fetch(`/api/calendar?year=${currentYear}&month=${currentMonth}`);
            const data = await response.json();

            const nextMonth = currentMonth === 12 ? 1 : currentMonth + 1;
            const nextYear = currentMonth === 12 ? currentYear + 1 : currentYear;
            const response2 = await fetch(`/api/calendar?year=${nextYear}&month=${nextMonth}`);
            const data2 = await response2.json();

            // Merge calendar data
            const allCalendarData = { ...data.calendar_data, ...data2.calendar_data };

            calendarDiv.innerHTML = '';

            // Calculate start date (today)
            const startDate = new Date(today);
            startDate.setHours(0, 0, 0, 0);

            // Get today's weekday (0=Sunday, convert to Monday=0)
            let todayWeekday = startDate.getDay();
            todayWeekday = todayWeekday === 0 ? 6 : todayWeekday - 1;

            // Add day headers - rotate so today's weekday is first
            const dayHeaders = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'];
            const rotatedHeaders = [...dayHeaders.slice(todayWeekday), ...dayHeaders.slice(0, todayWeekday)];
            rotatedHeaders.forEach(day => {
                const header = document.createElement('div');
                header.className = 'calendar-day-header';
                header.textContent = day;
                calendarDiv.appendChild(header);
            });

            // Add 14 days starting from today
            for (let i = 0; i < 14; i++) {
                const currentDate = new Date(startDate);
                currentDate.setDate(startDate.getDate() + i);

                const year = currentDate.getFullYear();
                const month = currentDate.getMonth() + 1;
                const day = currentDate.getDate();

                const dateStr = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
                const dayDiv = createCalendarDay(day, dateStr, allCalendarData[dateStr] || [], currentDate);
                calendarDiv.appendChild(dayDiv);
            }

            // Calculate how many empty cells we need to fill the last row
            const totalCells = 14;
            const remainingCells = (7 - (totalCells % 7)) % 7;
            for (let i = 0; i < remainingCells; i++) {
                const emptyDay = document.createElement('div');
                emptyDay.className = 'calendar-day other-month';
                calendarDiv.appendChild(emptyDay);
            }
        } else {
            // Month view: Show full month or from today to end of current month
            const isCurrentMonth = (currentYear === today.getFullYear() && currentMonth === today.getMonth() + 1);

            // Calculate last day of the month
            const lastDayOfMonth = new Date(currentYear, currentMonth, 0);
            const daysInMonth = lastDayOfMonth.getDate();

            titleElement.textContent = `${monthNames[currentMonth - 1]} ${currentYear}`;

            // Fetch calendar data for current month
            const response = await fetch(`/api/calendar?year=${currentYear}&month=${currentMonth}`);
            const data = await response.json();

            calendarDiv.innerHTML = '';

            // Add day headers
            const dayHeaders = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'];
            dayHeaders.forEach(day => {
                const header = document.createElement('div');
                header.className = 'calendar-day-header';
                header.textContent = day;
                calendarDiv.appendChild(header);
            });

            // Determine start day:
            // - Current month: start from today
            // - Other months: start from day 1
            const startDay = isCurrentMonth ? today.getDate() : 1;
            const firstDisplayDay = new Date(currentYear, currentMonth - 1, startDay);

            // Adjust for Monday start (0 = Sunday, need to convert to Monday = 0)
            let startDayOfWeek = firstDisplayDay.getDay();
            startDayOfWeek = startDayOfWeek === 0 ? 6 : startDayOfWeek - 1;

            // Add empty cells for days before the first displayed day
            for (let i = 0; i < startDayOfWeek; i++) {
                const emptyDay = document.createElement('div');
                emptyDay.className = 'calendar-day other-month';
                calendarDiv.appendChild(emptyDay);
            }

            // Add days from startDay to end of month
            for (let day = startDay; day <= daysInMonth; day++) {
                const currentDate = new Date(currentYear, currentMonth - 1, day);
                const dateStr = `${currentYear}-${String(currentMonth).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
                const dayDiv = createCalendarDay(day, dateStr, data.calendar_data[dateStr] || [], currentDate);
                calendarDiv.appendChild(dayDiv);
            }
        }

        // Restore scroll position if needed
        if (preserveScroll && scrollY !== null) {
            setTimeout(() => {
                window.scrollTo(0, scrollY);
            }, 0);
        }
    } catch (error) {
        console.error('Load calendar error:', error);
        calendarDiv.innerHTML = '<div class="empty-state"><p>Fehler beim Laden des Kalenders</p></div>';
    }
}

// Create calendar day element
function createCalendarDay(dayNumber, dateStr, episodes, dateObj) {
    const div = document.createElement('div');
    div.className = 'calendar-day';

    // Check if this is today
    const today = new Date();
    const todayStr = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`;
    if (dateStr === todayStr) {
        div.classList.add('today');
    }

    // Add day number only
    const dayNumberDiv = document.createElement('div');
    dayNumberDiv.className = 'calendar-day-number';
    dayNumberDiv.textContent = dayNumber;
    div.appendChild(dayNumberDiv);

    if (episodes.length > 0) {
        const episodesDiv = document.createElement('div');
        episodesDiv.className = 'calendar-episodes';

        episodes.forEach(item => {
            const episodeDiv = document.createElement('div');
            episodeDiv.className = 'calendar-episode';

            const img = document.createElement('img');
            const tooltip = document.createElement('div');
            tooltip.className = 'episode-tooltip';

            if (item.type === 'series') {
                img.src = item.poster_path || 'https://via.placeholder.com/45x65?text=?';
                img.alt = item.series_title;

                // For movies, show only title; for TV series, show S#E#
                if (item.media_type === 'movie') {
                    tooltip.textContent = item.series_title;
                } else {
                    tooltip.textContent = `${item.series_title} S${item.season}E${item.episode}`;
                }

                // Mark watched episodes
                if (item.watched) {
                    episodeDiv.classList.add('watched');
                }

                // Make clickable to toggle watched status
                episodeDiv.style.cursor = 'pointer';
                episodeDiv.dataset.seriesId = item.series_id;
                episodeDiv.dataset.season = item.season;
                episodeDiv.dataset.episode = item.episode;
                episodeDiv.addEventListener('click', async (e) => {
                    e.stopPropagation();
                    await toggleEpisodeWatched(item.series_id, item.season, item.episode);
                    loadCalendar(true);
                    loadWatchlist();
                });
            } else if (item.type === 'youtube') {
                img.src = item.image_path;
                img.alt = item.title;
                tooltip.textContent = item.title;
                episodeDiv.classList.add('youtube-calendar-item');

                // Check if title contains "Podcast" for special styling
                if (item.title.toLowerCase().includes('podcast')) {
                    img.classList.add('podcast-calendar-image');
                }

                // Mark watched videos
                if (item.watched) {
                    episodeDiv.classList.add('watched');
                }

                // Make clickable to toggle watched status
                episodeDiv.style.cursor = 'pointer';
                episodeDiv.dataset.videoId = item.id;
                episodeDiv.dataset.watchDate = item.watch_date || '';
                episodeDiv.addEventListener('click', async (e) => {
                    e.stopPropagation();
                    await toggleYoutubeWatched(item.id, item.watch_date);
                    loadCalendar(true);
                });
            }

            episodeDiv.appendChild(img);
            episodeDiv.appendChild(tooltip);
            episodesDiv.appendChild(episodeDiv);
        });

        div.appendChild(episodesDiv);
    }

    return div;
}

// Change month
function changeMonth(delta) {
    isDefaultView = false; // Switch to month view
    currentMonth += delta;

    if (currentMonth > 12) {
        currentMonth = 1;
        currentYear++;
    } else if (currentMonth < 1) {
        currentMonth = 12;
        currentYear--;
    }

    loadCalendar();
}

// Adjust series dates
async function adjustSeriesDates(direction) {
    const seriesId = document.getElementById('correctionSeriesSelect').value;
    const daysInput = document.getElementById('dayOffsetInput');

    if (!seriesId) {
        alert('Bitte wähle eine Serie aus');
        return;
    }

    const days = parseInt(daysInput.value) || 1;
    const offset = direction * days;

    try {
        const response = await fetch('/api/adjust-dates', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                series_id: parseInt(seriesId),
                days_offset: offset
            })
        });

        const result = await response.json();

        if (response.ok) {
            alert(`${result.episodes_updated} Episoden um ${offset > 0 ? '+' : ''}${offset} Tage verschoben`);
            loadCalendar();
            loadWatchlist();
        } else {
            alert(result.error || 'Fehler beim Anpassen der Termine');
        }
    } catch (error) {
        console.error('Adjust dates error:', error);
        alert('Fehler beim Anpassen der Termine');
    }
}

// Watchlist Functions
async function loadWatchlist(preserveScroll = false) {
    const watchlistDiv = document.getElementById('watchlistContent');
    const watchlistContainer = document.getElementById('watchlistContainer');

    // Save both container and window scroll positions if requested
    const savedContainerScrollTop = preserveScroll ? watchlistContainer.scrollTop : 0;
    const savedWindowScrollY = preserveScroll ? window.scrollY : 0;

    watchlistDiv.innerHTML = '<div class="loading">Lade Watchlist...</div>';

    try {
        const response = await fetch('/api/watchlist');
        const episodes = await response.json();

        if (episodes.length === 0) {
            watchlistDiv.innerHTML = '<div class="empty-state"><p>Keine verfügbaren Folgen</p></div>';
            return;
        }

        const today = new Date().toISOString().split('T')[0];

        // Group by series and separate watched/unwatched
        const seriesMap = {};
        episodes.forEach(ep => {
            if (!seriesMap[ep.series_id]) {
                seriesMap[ep.series_id] = {
                    series_id: ep.series_id,
                    series_title: ep.series_title,
                    poster_path: ep.poster_path,
                    unwatched: [],
                    watched: []
                };
            }

            // Add availability flag
            ep.isAvailable = ep.air_date <= today;

            if (ep.watched) {
                seriesMap[ep.series_id].watched.push(ep);
            } else {
                seriesMap[ep.series_id].unwatched.push(ep);
            }
        });

        // Create HTML with two main sections
        let html = '';

        // Nicht gesehen section
        html += `
            <div class="watchlist-section-header" onclick="toggleWatchlistSection('unwatched')">
                <h3>Nicht gesehen</h3>
            </div>
            <div id="unwatchedSection" class="watchlist-collapsible-section">
        `;
        const hasUnwatched = Object.values(seriesMap).some(s => s.unwatched.length > 0);

        if (hasUnwatched) {
            Object.values(seriesMap).forEach(series => {
                if (series.unwatched.length > 0) {
                    // Check if this series is expanded
                    const isExpanded = expandedSeriesIds.has(series.series_id);

                    // Count unavailable episodes
                    const unavailableEpisodes = series.unwatched.filter(ep => !ep.isAvailable);
                    const availableEpisodes = series.unwatched.filter(ep => ep.isAvailable);

                    html += `
                        <div class="watchlist-series-row" data-series-id="${series.series_id}">
                            <div class="watchlist-series-name">${series.series_title}</div>
                            <div class="watchlist-posters">
                                ${availableEpisodes.map(ep => createPosterHTML(ep, series.series_id)).join('')}
                                ${isExpanded ?
                                    unavailableEpisodes.map(ep => createPosterHTML(ep, series.series_id, 1)).join('') :
                                    (unavailableEpisodes.length > 0 ? createPosterHTML(unavailableEpisodes[0], series.series_id, unavailableEpisodes.length) : '')
                                }
                            </div>
                        </div>
                    `;
                }
            });
        } else {
            html += '<p class="empty-message">Keine ungesehenen Folgen</p>';
        }
        html += '</div>';

        // Gesehen section
        html += `
            <div class="watchlist-section-header watched-header" onclick="toggleWatchlistSection('watched')">
                <h3>Gesehen</h3>
            </div>
            <div id="watchedSection" class="watchlist-collapsible-section">
        `;
        const hasWatched = Object.values(seriesMap).some(s => s.watched.length > 0);

        if (hasWatched) {
            Object.values(seriesMap).forEach(series => {
                if (series.watched.length > 0) {
                    html += `
                        <div class="watchlist-series-row" data-series-id="${series.series_id}">
                            <div class="watchlist-series-name">${series.series_title}</div>
                            <div class="watchlist-posters">
                                ${series.watched.map(ep => createPosterHTML(ep, series.series_id)).join('')}
                            </div>
                        </div>
                    `;
                }
            });
        } else {
            html += '<p class="empty-message">Keine gesehenen Folgen</p>';
        }
        html += '</div>';

        watchlistDiv.innerHTML = html;

        // Add click event listeners
        const posterItems = watchlistDiv.querySelectorAll('.watchlist-poster-item');
        posterItems.forEach(item => {
            // Check if it's a collapsed future episodes item or any unavailable item
            if (item.classList.contains('future-episodes-collapsed') ||
                (item.classList.contains('unavailable') && item.dataset.available === 'false')) {
                item.addEventListener('click', expandFutureEpisodes);
            } else {
                item.addEventListener('click', toggleWatchedFromPoster);
            }
        });

        // Restore scroll positions if requested
        if (preserveScroll) {
            requestAnimationFrame(() => {
                watchlistContainer.scrollTop = savedContainerScrollTop;
                window.scrollTo(0, savedWindowScrollY);
            });
        }

    } catch (error) {
        console.error('Load watchlist error:', error);
        watchlistDiv.innerHTML = '<div class="error">Fehler beim Laden der Watchlist</div>';
    }
}

function createPosterHTML(ep, seriesId = null, totalUnavailable = 1) {
    const classes = ['watchlist-poster-item'];
    if (ep.watched) classes.push('watched');
    if (!ep.isAvailable) {
        classes.push('unavailable');
        if (totalUnavailable > 1) {
            classes.push('future-episodes-collapsed');
        }
    }

    // Format date as "18.1" for unavailable episodes or show count
    let dateOverlay = '';
    if (!ep.isAvailable) {
        if (totalUnavailable > 1) {
            // Show count of total unavailable episodes
            dateOverlay = `<div class="watchlist-date-overlay">+${totalUnavailable}</div>`;
        } else if (ep.air_date) {
            // Show date for single unavailable episode
            const date = new Date(ep.air_date);
            const day = date.getDate();
            const month = date.getMonth() + 1;
            dateOverlay = `<div class="watchlist-date-overlay">${day}.${month}</div>`;
        }
    }

    const dataAttrs = `
        data-series-id="${ep.series_id}"
        data-season="${ep.season_number}"
        data-episode="${ep.episode_number}"
        data-available="${ep.isAvailable}"
        ${totalUnavailable > 1 ? `data-total-unavailable="${totalUnavailable}"` : ''}
    `;

    return `
        <div class="${classes.join(' ')}"
             ${dataAttrs}
             title="${ep.series_title} - S${ep.season_number}E${ep.episode_number}: ${ep.episode_title}${!ep.isAvailable ? ' (noch nicht verfügbar)' : ''}">
            <img src="${ep.poster_path}"
                 alt="${ep.series_title}"
                 class="watchlist-poster">
            <div class="watchlist-episode-label">S${ep.season_number}E${ep.episode_number}</div>
            ${dateOverlay}
        </div>
    `;
}

async function expandFutureEpisodes(event) {
    event.stopPropagation();
    const item = event.currentTarget;
    const seriesId = parseInt(item.dataset.seriesId);

    // Toggle the series in the expanded set
    if (expandedSeriesIds.has(seriesId)) {
        expandedSeriesIds.delete(seriesId);
    } else {
        expandedSeriesIds.add(seriesId);
    }

    // Reload watchlist with current expanded state
    await loadWatchlist(true);
}

async function toggleWatchedFromPoster(event) {
    const item = event.currentTarget;

    // Don't allow toggling unavailable episodes
    if (item.dataset.available === 'false') {
        return;
    }

    const seriesId = parseInt(item.dataset.seriesId);
    const seasonNumber = parseInt(item.dataset.season);
    const episodeNumber = parseInt(item.dataset.episode);

    await toggleEpisodeWatched(seriesId, seasonNumber, episodeNumber);
    // Reload watchlist to move item between sections, preserving scroll position
    loadWatchlist(true);
    // Reload calendar to sync
    loadCalendar();
}

async function toggleYoutubeWatched(videoId, watchDate = null) {
    try {
        const response = await fetch(`/api/youtube/${videoId}/toggle`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                watch_date: watchDate
            })
        });

        if (!response.ok) {
            alert('Fehler beim Aktualisieren des Status');
        }
    } catch (error) {
        console.error('Toggle YouTube watched error:', error);
        alert('Fehler beim Aktualisieren des Status');
    }
}

async function toggleEpisodeWatched(seriesId, seasonNumber, episodeNumber) {
    try {
        const response = await fetch('/api/watchlist/toggle', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                series_id: seriesId,
                season_number: seasonNumber,
                episode_number: episodeNumber
            })
        });

        if (!response.ok) {
            alert('Fehler beim Aktualisieren des Status');
        }
        return response.ok;
    } catch (error) {
        console.error('Toggle watched error:', error);
        alert('Fehler beim Aktualisieren des Status');
        return false;
    }
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    const options = { day: '2-digit', month: '2-digit', year: 'numeric' };
    return date.toLocaleDateString('de-DE', options);
}

function toggleWatchlistSection(sectionId) {
    const section = document.getElementById(sectionId + 'Section');
    if (section) {
        section.classList.toggle('collapsed');
    }
}

// YouTube Videos Functions
async function loadYoutubeVideos() {
    const youtubeDiv = document.getElementById('youtubeList');
    youtubeDiv.innerHTML = '<div class="loading">Lade Videos...</div>';

    try {
        const response = await fetch('/api/youtube');
        const videos = await response.json();

        if (videos.length === 0) {
            youtubeDiv.innerHTML = '<div class="empty-state"><p>Noch keine Videos hinzugefügt</p></div>';
            return;
        }

        youtubeDiv.innerHTML = '';
        videos.forEach(v => {
            const item = createYoutubeItem(v);
            youtubeDiv.appendChild(item);
        });
    } catch (error) {
        console.error('Load YouTube videos error:', error);
        youtubeDiv.innerHTML = '<div class="empty-state"><p>Fehler beim Laden der Videos</p></div>';
    }
}

function createYoutubeItem(video) {
    const div = document.createElement('div');
    div.className = 'youtube-item';

    let dateDisplay = '';
    if (video.recurring_day !== null && video.recurring_day !== undefined) {
        const days = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'];
        dateDisplay = `Jeden ${days[video.recurring_day]}`;

        // Add date range if specified
        if (video.recurring_start_date || video.recurring_end_date) {
            const startStr = video.recurring_start_date
                ? new Date(video.recurring_start_date).toLocaleDateString('de-DE')
                : '...';
            const endStr = video.recurring_end_date
                ? new Date(video.recurring_end_date).toLocaleDateString('de-DE')
                : '...';
            dateDisplay += ` (${startStr} - ${endStr})`;
        }
    } else if (video.watch_date) {
        const dateObj = new Date(video.watch_date);
        dateDisplay = dateObj.toLocaleDateString('de-DE');
    }

    div.innerHTML = `
        <img src="${video.image_path}" alt="${video.title}">
        <div class="youtube-item-info">
            <h3>${video.title}</h3>
            <p>${dateDisplay}</p>
            <div class="youtube-item-actions">
                <button class="btn-delete-yt" onclick="deleteYoutubeVideo(${video.id})">Löschen</button>
            </div>
        </div>
    `;

    return div;
}

async function addYoutubeVideo() {
    const titleInput = document.getElementById('youtubeTitle');
    const dateInput = document.getElementById('youtubeDate');
    const recurringSelect = document.getElementById('youtubeRecurringDay');
    const recurringStartInput = document.getElementById('recurringStartDate');
    const recurringEndInput = document.getElementById('recurringEndDate');
    const imageInput = document.getElementById('youtubeImage');
    const dateType = document.querySelector('input[name="dateType"]:checked').value;

    const title = titleInput.value.trim();
    const imageFile = imageInput.files[0];

    if (!title || !imageFile) {
        alert('Bitte Titel und Bild ausfüllen');
        return;
    }

    // Validate based on date type
    if (dateType === 'single' && !dateInput.value) {
        alert('Bitte Datum auswählen');
        return;
    }

    if (dateType === 'recurring' && !recurringSelect.value) {
        alert('Bitte Wochentag auswählen');
        return;
    }

    const formData = new FormData();
    formData.append('title', title);
    formData.append('image', imageFile);

    if (dateType === 'single') {
        formData.append('watch_date', dateInput.value);
    } else {
        formData.append('recurring_day', recurringSelect.value);

        // Add optional start and end dates for recurring videos
        if (recurringStartInput.value) {
            formData.append('recurring_start_date', recurringStartInput.value);
        }
        if (recurringEndInput.value) {
            formData.append('recurring_end_date', recurringEndInput.value);
        }
    }

    try {
        const response = await fetch('/api/youtube', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            alert('Video hinzugefügt!');
            titleInput.value = '';
            dateInput.value = '';
            recurringSelect.value = '';
            recurringStartInput.value = '';
            recurringEndInput.value = '';
            imageInput.value = '';
            loadYoutubeVideos();
            loadCalendar();
        } else {
            alert(result.error || 'Fehler beim Hinzufügen des Videos');
        }
    } catch (error) {
        console.error('Add YouTube video error:', error);
        alert('Fehler beim Hinzufügen des Videos');
    }
}

async function deleteYoutubeVideo(videoId) {
    if (!confirm('Video wirklich löschen?')) return;

    try {
        const response = await fetch(`/api/youtube/${videoId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadYoutubeVideos();
        } else {
            alert('Fehler beim Löschen');
        }
    } catch (error) {
        console.error('Delete YouTube video error:', error);
        alert('Fehler beim Löschen');
    }
}
