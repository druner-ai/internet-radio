(function() {
    const audioElement = document.getElementById('audio-player');
    let _muted = false;
    let _lastVolume = 0.8;

    window.audio = {
        play: function(station, bitrate) {
            if (!station || !station.streams || !station.streams.length) return;
            const want = Number(bitrate);
            const stream = station.streams.find(s => Number(s.bitrate) === want)
                           || station.streams[0];
            if (!stream) return;
            audioElement.src = stream.url;
            audioElement.load();
            audioElement.play().catch(e => console.log('Playback error:', e));
        },

        stop: function() {
            audioElement.pause();
            audioElement.removeAttribute('src');
            audioElement.load();
        },

        setVolume: function(v) {
            const vol = Math.max(0, Math.min(1, v));
            audioElement.volume = vol;
            _muted = false;
            if (vol > 0) _lastVolume = vol;
        },

        toggleMute: function() {
            if (_muted) {
                audioElement.volume = _lastVolume;
                _muted = false;
            } else {
                _lastVolume = audioElement.volume || 0.8;
                audioElement.volume = 0;
                _muted = true;
            }
            return _muted;
        },

        isPlaying: function() {
            return !!audioElement.src && !audioElement.paused;
        }
    };
})();
