const Storage = {
    _key: 'radio_favorites',
    getFavorites() {
        const data = localStorage.getItem(this._key);
        return data ? JSON.parse(data) : [];
    },
    addFavorite(id) {
        const favs = this.getFavorites();
        if (!favs.includes(id)) {
            favs.push(id);
            localStorage.setItem(this._key, JSON.stringify(favs));
        }
    },
    removeFavorite(id) {
        let favs = this.getFavorites();
        favs = favs.filter(fid => fid !== id);
        localStorage.setItem(this._key, JSON.stringify(favs));
    },
    isFavorite(id) {
        return this.getFavorites().includes(id);
    }
};
