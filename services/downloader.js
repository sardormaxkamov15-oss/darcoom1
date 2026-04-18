const { exec } = require('youtube-dl-exec'); // or yt-dlp-exec if it works
const path = require('path');
const fs = require('fs');
const ytDlp = require('yt-dlp-exec');

const downloadAudio = async (url, title) => {
    try {
        // Sanitize title for filename
        const safeTitle = title.replace(/[^a-z0-9]/gi, '_').toLowerCase();
        const outputPath = path.join(__dirname, `../temp_${safeTitle}_${Date.now()}.mp3`);

        await ytDlp(url, {
            extractAudio: true,
            audioFormat: 'mp3',
            audioQuality: 0, // Best quality (usually 320 or original)
            output: outputPath,
            noCheckCertificates: true,
            noWarnings: true,
            preferFreeFormats: true,
        });

        // Check if file exists (because yt-dlp might append .mp3 if it was missing)
        // Usually, with the output flag and audio format, output path should be correct.
        if (fs.existsSync(outputPath)) {
            return outputPath;
        }

        // Just in case yt-dlp added a different extension initially before converting
        return null;
    } catch (error) {
        console.error('Error downloading audio:', error);
        return null;
    }
};

module.exports = { downloadAudio };
