// Persistent storage for radio preferences (безопасно: localStorage может быть недоступен в PWA)
const THEME_KEY = 'radio:theme';
const STATION_KEY = 'radio:station';
const BITRATE_KEY = 'radio:bitrate';

function _read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
}
function _write(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* ignore */ }
}

function getTheme() {
    return _read(THEME_KEY);
}

function setTheme(theme) {
    _write(THEME_KEY, theme);
}

function getSelectedStation() {
    return _read(STATION_KEY);
}

function setSelectedStation(stationId) {
    _write(STATION_KEY, stationId);
}

function getSelectedBitrate() {
    const val = _read(BITRATE_KEY);
    return val ? parseInt(val, 10) : null;
}

function setSelectedBitrate(bitrate) {
    _write(BITRATE_KEY, bitrate);
}
