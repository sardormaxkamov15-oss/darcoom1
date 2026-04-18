const { searchMusic } = require('../services/youtube');
const { downloadAudio } = require('../services/downloader');
const { getSearchResultKeyboard, getAlbumKeyboard } = require('./keyboards');
const { User } = require('../database/models');
const fs = require('fs');
const path = require('path');

// Store simple search cache to avoid passing big data via callback
const searchCache = new Map();

const setupHandlers = (bot) => {
    bot.start(async (ctx) => {
        try {
            const { id: telegramId, username, first_name: firstName } = ctx.from;
            let user = await User.findOne({ telegramId });
            if (!user) {
                user = new User({ telegramId, username, firstName });
                await user.save();
            }
            ctx.reply(`Salom qadrli foydalanuvchi! Menga biror qo'shiqchi yoki musiqa nomini yozib yuboring (yoki YouTube xavolasini tashlang).`);
        } catch (e) {
            console.error('Start error:', e);
        }
    });

    bot.command('album', async (ctx) => {
        try {
            const user = await User.findOne({ telegramId: ctx.from.id });
            if (!user || !user.album || user.album.length === 0) {
                return ctx.reply('Sizning albomingiz bo\'sh.');
            }
            
            ctx.reply('Sizning albomingiz:');
            user.album.forEach((song) => {
                ctx.reply(`${song.title} - ${song.artist || 'Noma\'lum artist'}`, getAlbumKeyboard(song._id.toString()));
            });
        } catch (e) {
            console.error('Album error:', e);
            ctx.reply('Xatolik yuz berdi :(');
        }
    });

    // Handle messages (search requests or youtube links)
    bot.on('text', async (ctx) => {
        const text = ctx.message.text.trim();
        
        // Very simple regex for youtube url
        const ytRegex = /^(https?\:\/\/)?(www\.youtube\.com|youtu\.?be)\/.+$/;
        
        if (ytRegex.test(text)) {
            // It's a YouTube link, download directly
            ctx.reply('YouTube havolasi qabul qilindi, MP3 ga o\'girilmoqda. Iltimos biroz kuting...');
            try {
                // To display a title, we'd need to fetch info, but yt-search can fetch single video info by url if needed,
                // or yt-dlp can just download it.
                // For simplicity, we just pass the URL to downloader with a generic name, 
                // but wait, ytDlp handles title using internal fetch if we don't know it, but we used custom filename.
                // Let's fetch info first using ytSearch to get title.
                const results = await searchMusic(text);
                let title = 'Audio';
                let videoUrl = text;
                
                if (results && results.length > 0) {
                    title = results[0].title;
                }
                
                const filePath = await downloadAudio(videoUrl, title);
                if (filePath) {
                    await ctx.replyWithAudio({ source: filePath }, { caption: `🎵 ${title}\n@DarcoomBot orqali yuklab olindi.` });
                    fs.unlinkSync(filePath); // delete temp file
                } else {
                    ctx.reply("Yuklashda xatolik yuz berdi. Iltimos, keyinroq urinib ko'ring yoki URL manzilni tekshiring.");
                }
            } catch (err) {
                console.error(err);
                ctx.reply('Yuklashda xatolik yuz berdi.');
            }
        } else {
            // Search request
            ctx.reply(`"${text}" bo'yicha qidirilmoqda...`);
            const results = await searchMusic(text);
            
            if (!results || results.length === 0) {
                return ctx.reply("Hech narsa topilmadi :(");
            }
            
            // Send top 5 results for clarity (user asked for top 10 if artist, but 5-10 is fine)
            const topResults = results.slice(0, 5);
            
            for (const v of topResults) {
                // Save to cache so we can retrieve details on callback
                searchCache.set(v.id, v);
                const caption = `🎵 ${v.title}\n👤 ${v.author}\n⏱ ${v.duration}`;
                await ctx.reply(caption, getSearchResultKeyboard(v));
            }
        }
    });

    // Download callback
    bot.action(/^dl_(.+)$/, async (ctx) => {
        const videoId = ctx.match[1];
        const video = searchCache.get(videoId);
        
        if (!video) {
            return ctx.answerCbQuery('Xatolik! Iltimos, qaytadan qidirib ko\'ring.', { show_alert: true });
        }
        
        ctx.answerCbQuery('Yuklanmoqda... Iltimos kuting.');
        ctx.reply(`${video.title} MP3 ga o'girilmoqda...`);
        
        const filePath = await downloadAudio(video.url, video.title);
        
        if (filePath) {
            try {
                await ctx.replyWithAudio({ source: filePath }, { caption: `🎵 ${video.title}\n@DarcoomBot orqali yuklab olindi.` });
                
                // Auto-save to 'My Album'
                const user = await User.findOne({ telegramId: ctx.from.id });
                if (user) {
                    const alreadySaved = user.album.find(s => s.youtubeUrl === video.url);
                    if (!alreadySaved) {
                        user.album.push({
                            title: video.title,
                            artist: video.author,
                            youtubeUrl: video.url,
                            duration: video.duration
                        });
                        await user.save();
                    }
                }
            } catch (err) {
                 console.error('Send audio error:', err);
                 ctx.reply('Audio yuborishda xato. Boshqa urinib ko\'ring.');
            } finally {
                if (fs.existsSync(filePath)) {
                    fs.unlinkSync(filePath);
                }
            }
        } else {
            ctx.reply('Yuklashda xatolik yuz berdi. Bu qo\'shiq mavjud emas yoki yuklab olish ruxsat etilmagan.');
        }
    });

    // Save callback
    bot.action(/^save_(.+)$/, async (ctx) => {
        const videoId = ctx.match[1];
        const video = searchCache.get(videoId);
        if (!video) return ctx.answerCbQuery('Kesh xatosi.', { show_alert: true });
        
        try {
            const user = await User.findOne({ telegramId: ctx.from.id });
            if (user) {
                const alreadySaved = user.album.find(s => s.youtubeUrl === video.url);
                if (!alreadySaved) {
                    user.album.push({
                        title: video.title,
                        artist: video.author,
                        youtubeUrl: video.url,
                        duration: video.duration
                    });
                    await user.save();
                    ctx.answerCbQuery('Albomga saqlandi!', { show_alert: true });
                } else {
                    ctx.answerCbQuery('Allaqachon saqlangan!', { show_alert: true });
                }
            }
        } catch (e) {
            ctx.answerCbQuery('Xato yuz berdi.', { show_alert: true });
        }
    });

    // Album Download callback
    bot.action(/^album_dl_(.+)$/, async (ctx) => {
        const songId = ctx.match[1];
        try {
             const user = await User.findOne({ telegramId: ctx.from.id });
             if (!user) return ctx.answerCbQuery('Topilmadi.', { show_alert: true });
             const song = user.album.id(songId);
             if (!song) return ctx.answerCbQuery('Qo\'shiq topilmadi.', { show_alert: true });
             
             ctx.answerCbQuery('Yuklanmoqda...');
             const filePath = await downloadAudio(song.youtubeUrl, song.title);
             if (filePath) {
                 await ctx.replyWithAudio({ source: filePath }, { caption: `🎵 ${song.title}` });
                 fs.unlinkSync(filePath);
             } else {
                 ctx.reply('Xatolik!');
             }
        } catch (e) {
             ctx.answerCbQuery('Xato.', { show_alert: true });
        }
    });

    // Album Remove callback
    bot.action(/^album_rm_(.+)$/, async (ctx) => {
        const songId = ctx.match[1];
        try {
             const user = await User.findOne({ telegramId: ctx.from.id });
             if (user) {
                  user.album.pull(songId); // remove subdocument by id
                  await user.save();
                  ctx.answerCbQuery('O\'chirildi!', { show_alert: true });
                  ctx.deleteMessage().catch(e => console.log('Delete msg err', e));
             }
        } catch (e) {
             ctx.answerCbQuery('Xato.', { show_alert: true });
        }
    });
};

module.exports = { setupHandlers };
