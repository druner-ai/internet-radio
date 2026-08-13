(function() {
    'use strict';

    function applyTheme(theme) {
        document.documentElement.dataset.theme = theme;
    }

    function getPreferredTheme() {
        var saved = localStorage.getItem('radio-theme');
        if (saved === 'light' || saved === 'dark') {
            return saved;
        }
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }

    var currentTheme = getPreferredTheme();
    applyTheme(currentTheme);

    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function(e) {
        var saved = localStorage.getItem('radio-theme');
        if (!saved || saved === 'auto') {
            applyTheme(e.matches ? 'dark' : 'light');
        }
    });
})();
