// Persistent storage for radio preferences

const THEME_KEY = 'radio:theme';
const STATION_KEY = 'radio:station';
const BITRATE_KEY = 'radio:bitrate';

function getTheme() {
    const stored = localStorage.getItem(THEME_KEY);
    return stored || null;
}

function setTheme(theme) {
    localStorage.setItem(THEME_KEY, theme);
}

function getSelectedStation() {
    return localStorage.getItem(STATION_KEY);
}

function setSelectedStation(stationId) {
    localStorage.setItem(STATION_KEY, stationId);
}

function getSelectedBitrate() {
    const val = localStorage.getItem(BITRATE_KEY);
    return val ? parseInt(val, 10) : null;
}

function setSelectedBitrate(bitrate) {
    localStorage.setItem(BITRATE_KEY, bitrate);
}