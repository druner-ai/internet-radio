window.storage = (function() {
    return {
        getQuality: function(stationId) {
            const val = localStorage.getItem(`quality_${stationId}`);
            return val ? parseInt(val, 10) : null;
        },
        setQuality: function(stationId, bitrate) {
            localStorage.setItem(`quality_${stationId}`, bitrate);
        }
    };
})();
