const mongoose = require('mongoose');

const Schema = mongoose.Schema;

const songSchema = new Schema({
    title: { type: String, required: true },
    artist: { type: String },
    youtubeUrl: { type: String, required: true },
    duration: { type: String },
    savedAt: { type: Date, default: Date.now }
});

const userSchema = new Schema({
    telegramId: { type: Number, required: true, unique: true },
    username: { type: String },
    firstName: { type: String },
    album: [songSchema],
    joinedAt: { type: Date, default: Date.now }
});

const User = mongoose.model('User', userSchema);

module.exports = { User };
