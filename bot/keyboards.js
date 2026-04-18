const { Markup } = require('telegraf');

const getSearchResultKeyboard = (video) => {
    return Markup.inlineKeyboard([
        [Markup.button.callback('⬇️ Download MP3', `dl_${video.id}`)],
        [Markup.button.callback('❤️ Save to Album', `save_${video.id}`)]
    ]);
};

const getAlbumKeyboard = (songId) => {
    return Markup.inlineKeyboard([
        [Markup.button.callback('⬇️ Download MP3', `album_dl_${songId}`)],
        [Markup.button.callback('❌ Remove', `album_rm_${songId}`)]
    ]);
};

module.exports = { getSearchResultKeyboard, getAlbumKeyboard };
