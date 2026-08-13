const AudioPlayer = {
    _audio: null,
    init() {
        this._audio = document.getElementById('audio-player');
    },
    play(url) {
        if (!this._audio) this.init();
        this._audio.src = url;
        this._audio.play().catch(e => console.error('Playback failed:', e));
    },
    stop() {
        if (!this._audio) this.init();
        this._audio.pause();
        this._audio.src = '';
    },
    setVolume(value) {
        if (!this._audio) this.init();
        this._audio.volume = parseFloat(value);
    }
};
