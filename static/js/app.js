document.addEventListener('DOMContentLoaded', () => {
    const stationsList = document.getElementById('stations-list');
    const searchInput = document.getElementById('search-input');
    const genreSelect = document.getElementById('genre-select');
    const stopBtn = document.querySelector('.stop-btn');
    const volumeSlider = document.getElementById('volume-slider');

    let allStations = [];

    // Initialize audio player
    AudioPlayer.init();

    // Load stations from API
    async function loadStations() {
        try {
            const response = await fetch('/api/stations');
            if (!response.ok) throw new Error('Failed to fetch stations');
            const data = await response.json();
            allStations = data.stations;
            populateGenreFilter();
            renderStations();
        } catch (error) {
            console.error('Error loading stations:', error);
            stationsList.innerHTML = '<p>Ошибка загрузки станций</p>';
        }
    }

    function populateGenreFilter() {
        const genres = [...new Set(allStations.map(s => s.genre))].sort();
        genreSelect.innerHTML = '<option value="">Все жанры</option>';
        genres.forEach(genre => {
            const option = document.createElement('option');
            option.value = genre;
            option.textContent = genre;
            genreSelect.appendChild(option);
        });
    }

    function filterStations() {
        const searchTerm = searchInput.value.toLowerCase();
        const selectedGenre = genreSelect.value;
        return allStations.filter(station => {
            const matchesSearch = !searchTerm || station.name.toLowerCase().includes(searchTerm);
            const matchesGenre = !selectedGenre || station.genre === selectedGenre;
            return matchesSearch && matchesGenre;
        });
    }

    function renderStations() {
        const filtered = filterStations();
        stationsList.innerHTML = '';
        if (filtered.length === 0) {
            stationsList.innerHTML = '<p>Станции не найдены</p>';
            return;
        }
        filtered.forEach(station => {
            const div = document.createElement('div');
            div.className = 'station';
            div.setAttribute('data-station-id', station.id);
            div.innerHTML = `
                <span class="station-name">${escapeHtml(station.name)}</span>
                <span class="station-genre">${escapeHtml(station.genre)}</span>
                <button class="play-btn">Play</button>
                <button class="fav-btn ${Storage.isFavorite(station.id) ? 'active' : ''}">Favorite</button>
            `;
            stationsList.appendChild(div);

            // Add event listeners
            const playBtn = div.querySelector('.play-btn');
            playBtn.addEventListener('click', () => {
                AudioPlayer.play(station.url);
            });

            const favBtn = div.querySelector('.fav-btn');
            favBtn.addEventListener('click', () => {
                if (Storage.isFavorite(station.id)) {
                    Storage.removeFavorite(station.id);
                    favBtn.classList.remove('active');
                } else {
                    Storage.addFavorite(station.id);
                    favBtn.classList.add('active');
                }
            });
        });
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Event listeners for controls
    searchInput.addEventListener('input', renderStations);
    genreSelect.addEventListener('change', renderStations);

    stopBtn.addEventListener('click', () => {
        AudioPlayer.stop();
    });

    volumeSlider.addEventListener('input', (e) => {
        AudioPlayer.setVolume(e.target.value);
    });

    // Initial load
    loadStations();
});
