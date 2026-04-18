require('dotenv').config();
const { Telegraf } = require('telegraf');
const connectDB = require('./database/connection');
const { setupHandlers } = require('./bot/handlers');

const bot = new Telegraf(process.env.BOT_TOKEN);

const startBot = async () => {
    // 1. Connect to MongoDB
    await connectDB();
    
    // 2. Setup BOT handlers
    setupHandlers(bot);
    
    // 3. Start Bot
    bot.launch()
        .then(() => console.log('✅ Telegram Bot started!'))
        .catch(err => console.error('❌ Bot launch error:', err));
};

// Enable graceful stop
process.once('SIGINT', () => bot.stop('SIGINT'));
process.once('SIGTERM', () => bot.stop('SIGTERM'));

startBot();
