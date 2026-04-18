const ytSearch = require('yt-search');

const searchMusic = async (query) => {
    try {
        const result = await ytSearch(query);
        // Get top 10 videos
        const videos = result.videos.slice(0, 10);
        return videos.map(v => ({
            title: v.title,
            author: v.author.name,
            duration: v.timestamp,
            url: v.url,
            id: v.videoId,
            thumbnail: v.thumbnail
        }));
    } catch (error) {
        console.error('Error in searchMusic:', error);
        return [];
    }
};

module.exports = { searchMusic };
