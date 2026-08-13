(function() {
    const stationListEl = document.getElementById('station-list');
    const searchInput = document.getElementById('search');
    const genreSelect = document.getElementById('genre-filter');
    const playerDiv = document.getElementById('player');
    const nowPlayingEl = document.getElementById('now-playing');
    const qualitySelectorEl = document.getElementById('quality-selector');

    let allStations = [];
    let currentStation = null;

    async function loadStations() {
        const params = new URLSearchParams();
        if (searchInput.value) params.set('search', searchInput.value);
        if (genreSelect.value) params.set('genre', genreSelect.value);
        const resp = await fetch(`/api/stations?${params}`);
        if (!resp.ok) return;
        const data = await resp.json();
        allStations = data.stations;
        renderStationList();
    }

    async function loadGenres() {
        const resp = await fetch('/api/genres');
        if (resp.ok) {
            const data = await resp.json();
            data.genres.forEach(genre => {
                const option = document.createElement('option');
                option.value = genre;
                option.textContent = genre;
                genreSelect.appendChild(option);
            });
        }
    }

    function renderStationList() {
        stationListEl.innerHTML = '';
        allStations.forEach(station => {
            const card = document.createElement('div');
            card.className = 'station-card';
            card.innerHTML = `<h3>${escapeHtml(station.name)}</h3><p>${escapeHtml(station.genre)}</p>`;
            card.addEventListener('click', () => selectStation(station));
            stationListEl.appendChild(card);
        });
    }

    function selectStation(station) {
        currentStation = station;
        playerDiv.style.display = 'block';
        nowPlayingEl.textContent = station.name;
        const streams = station.streams || [];
        if (streams.length === 0) {
            nowPlayingEl.textContent += ' (no streams)';
            return;
        }
        const savedBitrate = window.storage.getQuality(station.id);
        let bitrate;
        if (savedBitrate && streams.some(s => s.bitrate === savedBitrate)) {
            bitrate = savedBitrate;
        } else {
            bitrate = streams[0].bitrate;
        }
        window.storage.setQuality(station.id, bitrate);
        renderQualitySelector(streams, bitrate);
        window.audio.play(station, bitrate);
    }

    function renderQualitySelector(streams, activeBitrate) {
        qualitySelectorEl.innerHTML = '';
        streams.forEach(stream => {
            const btn = document.createElement('button');
            btn.textContent = `${stream.bitrate} kbps`;
            btn.className = 'quality-btn';
            if (stream.bitrate === activeBitrate) {
                btn.classList.add('active');
            }
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                if (currentStation) {
                    window.storage.setQuality(currentStation.id, stream.bitrate);
                    renderQualitySelector(streams, stream.bitrate);
                    window.audio.play(currentStation, stream.bitrate);
                }
            });
            qualitySelectorEl.appendChild(btn);
        });
    }

    function escapeHtml(text) {
        const map = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;'};
        return text.replace(/[&<>"']/g, m => map[m]);
    }

    function debounce(fn, delay) {
        let timer;
        return function() {
            clearTimeout(timer);
            timer = setTimeout(fn, delay);
        };
    }

    searchInput.addEventListener('input', debounce(loadStations, 300));
    genreSelect.addEventListener('change', loadStations);

    // Initial load
    loadGenres();
    loadStations();
})();
