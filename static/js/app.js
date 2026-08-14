(function() {
    'use strict';

    // Theme management
    const themeToggle = document.getElementById('theme-toggle');
    const htmlElement = document.documentElement;

    function applyTheme(theme) {
        htmlElement.setAttribute('data-theme', theme);
        themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
    }

    function initializeTheme() {
        const savedTheme = getTheme();
        if (savedTheme) {
            applyTheme(savedTheme);
        } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            applyTheme('dark');
        } else {
            applyTheme('light');
        }
    }

    themeToggle.addEventListener('click', function() {
        const current = htmlElement.getAttribute('data-theme');
        const newTheme = current === 'dark' ? 'light' : 'dark';
        applyTheme(newTheme);
        setTheme(newTheme);
    });

    // App state
    let allStations = [];
    let currentStation = null;
    let currentBitrate = null;

    // DOM elements
    const stationListEl = document.getElementById('station-list');
    const searchInput = document.getElementById('station-search');
    const genreFilter = document.getElementById('genre-filter');
    const nowPlayingTitle = document.getElementById('now-playing-title');
    const nowPlayingGenre = document.getElementById('now-playing-genre');
    const nowPlayingDescription = document.getElementById('now-playing-description');
    const btnPlay = document.getElementById('btn-play');
    const btnStop = document.getElementById('btn-stop');
    const volumeSlider = document.getElementById('volume-slider');
    const volumeValue = document.getElementById('volume-value');
    const btnMute = document.getElementById('btn-mute');
    const qualitySelector = document.getElementById('quality-selector');

    // Fetch stations from API
    async function loadStations() {
        try {
            const resp = await fetch('/api/stations');
            const data = await resp.json();
            allStations = data.stations;
            populateGenreFilter();
            renderStationList(allStations);
            const lastId = getSelectedStation();
            if (lastId) {
                const station = allStations.find(s => s.id == lastId);
                if (station) selectStation(station);
            }
        } catch (err) {
            stationListEl.innerHTML = '<div class="station-item">Failed to load stations.</div>';
        }
    }

    function populateGenreFilter() {
        const genres = [...new Set(allStations.map(s => s.genre))].sort();
        genreFilter.innerHTML = '<option value="">All genres</option>';
        genres.forEach(g => {
            const opt = document.createElement('option');
            opt.value = g;
            opt.textContent = g;
            genreFilter.appendChild(opt);
        });
    }

    function filterStations() {
        const searchTerm = searchInput.value.toLowerCase();
        const genre = genreFilter.value;
        const filtered = allStations.filter(s => {
            const nameMatch = !searchTerm || s.name.toLowerCase().includes(searchTerm);
            const genreMatch = !genre || s.genre === genre;
            return nameMatch && genreMatch;
        });
        renderStationList(filtered);
    }

    function renderStationList(stations) {
        stationListEl.innerHTML = '';
        if (stations.length === 0) {
            stationListEl.innerHTML = '<div class="station-item">No stations found.</div>';
            return;
        }
        stations.forEach(station => {
            const div = document.createElement('div');
            div.className = 'station-item' + (currentStation && currentStation.id == station.id ? ' is-active' : '');
            const nameEl = document.createElement('div');
            nameEl.className = 'station-item-name';
            nameEl.textContent = station.name;
            div.appendChild(nameEl);
            if (station.description) {
                const descEl = document.createElement('div');
                descEl.className = 'station-item-desc';
                descEl.textContent = station.description;
                div.appendChild(descEl);
            }
            div.addEventListener('click', () => selectStation(station));
            stationListEl.appendChild(div);
        });
    }

    function updatePlayButton() {
        btnPlay.textContent = window.audio.isPlaying() ? '⏸ Pause' : '▶ Play';
    }

    function playCurrent() {
        if (!currentStation) return;
        const bitrate = currentBitrate ||
            (currentStation.streams && currentStation.streams[0] && currentStation.streams[0].bitrate);
        window.audio.play(currentStation, bitrate);
        updatePlayButton();
    }

    function selectStation(station) {
        currentStation = station;
        setSelectedStation(station.id);
        nowPlayingTitle.textContent = station.name;
        nowPlayingGenre.textContent = station.genre;
        nowPlayingDescription.textContent = station.description || '';

        document.querySelectorAll('.station-item').forEach(el => {
            el.classList.remove('is-active');
            if (el.textContent.includes(station.name)) el.classList.add('is-active');
        });

        renderQualityButtons(station.streams);
        playCurrent();
    }

    function renderQualityButtons(streams) {
        qualitySelector.innerHTML = '';
        if (!streams || streams.length === 0) return;

        const savedBitrate = getSelectedBitrate();
        const hasSaved = streams.some(s => Number(s.bitrate) === Number(savedBitrate));
        currentBitrate = hasSaved ? Number(savedBitrate) : Number(streams[0].bitrate);

        streams.forEach(stream => {
            const btn = document.createElement('button');
            btn.className = 'quality-btn';
            btn.textContent = stream.bitrate + ' kbps';
            btn.dataset.bitrate = stream.bitrate;
            if (Number(stream.bitrate) === currentBitrate) {
                btn.classList.add('is-active');
            }
            btn.addEventListener('click', function() {
                currentBitrate = Number(stream.bitrate);
                setSelectedBitrate(stream.bitrate);
                document.querySelectorAll('.quality-btn').forEach(b => b.classList.remove('is-active'));
                this.classList.add('is-active');
                playCurrent();
            });
            qualitySelector.appendChild(btn);
        });
    }

    // Event listeners
    searchInput.addEventListener('input', filterStations);
    genreFilter.addEventListener('change', filterStations);

    btnPlay.addEventListener('click', function() {
        if (!currentStation) return;
        if (window.audio.isPlaying()) {
            window.audio.stop();
        } else {
            playCurrent();
        }
        updatePlayButton();
    });

    btnStop.addEventListener('click', function() {
        window.audio.stop();
        updatePlayButton();
    });

    volumeSlider.addEventListener('input', function() {
        window.audio.setVolume(Number(this.value) / 100);
        volumeValue.textContent = this.value + '%';
    });

    btnMute.addEventListener('click', function() {
        const muted = window.audio.toggleMute();
        btnMute.textContent = muted ? '🔇' : '🔊';
        volumeValue.textContent = muted ? '0%' : (volumeSlider.value + '%');
    });

    // Initialize — loadStations ВСЕГДА вызывается, даже если тема/громкость упали
    try { initializeTheme(); } catch (e) { console.log('theme init error:', e); }
    try {
        window.audio.setVolume(Number(volumeSlider.value) / 100);
        volumeValue.textContent = volumeSlider.value + '%';
    } catch (e) { console.log('volume error:', e); }
    loadStations();
})();
