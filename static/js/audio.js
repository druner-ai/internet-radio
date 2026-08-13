(function() {
    const audioElement = document.getElementById('audio');
    window.audio = {
        play: function(station, bitrate) {
            if (!station || !station.streams) return;
            const stream = station.streams.find(s => s.bitrate === bitrate);
            if (stream) {
                audioElement.src = stream.url;
                audioElement.load();
                audioElement.play().catch(e => console.log('Playback error:', e));
            }
        }
    };
})();
