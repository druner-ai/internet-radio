(function() {
    const audioElement = document.getElementById('audio-player');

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
            audioElement.volume = Math.max(0, Math.min(1, v));
        },

        isPlaying: function() {
            return !!audioElement.src && !audioElement.paused;
        }
    };
})();
