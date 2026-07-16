# 🎵 MusicBot – Professional Telegram Voice Chat Music Bot

A production-ready Telegram Voice Chat music bot built with **Pyrogram v2** and **PyTgCalls**, designed to stream high-quality audio into group voice chats. Ships with MongoDB persistence, an inline-keyboard UI, thumbnail cards, sudo/admin controls, and one-click deployment to **Railway** and **Docker**.

---

## ✨ Features

### 🎧 Music
`/play` `/pause` `/resume` `/skip` `/stop` `/queue` `/join` `/leave` `/volume` `/loop` `/shuffle` `/playlist` `/lyrics`

### 🛠 Utility
`/start` `/help` `/ping` `/alive` `/stats`

### 🛡 Admin & Owner
`/adminonly` `/sudo` `/blchat` `/gban` `/ungban` `/broadcast` `/restart` `/update` `/logs`

### 🤖 Assistant (Userbot)
- Logs in with a **STRING_SESSION**
- **Auto-login** on startup
- **Auto-joins** groups via invite link
- **Auto-reconnect** on disconnection
- Works simultaneously across **multiple groups**
- Sends a clear error if it's missing admin rights

### 🎛 Player
- Direct stream into Telegram Voice Chat
- **Per-chat queue** with auto-next
- HD audio via `bestaudio` + FFmpeg
- Robust error handling & retry
- Inline keyboard controls (⏸ ▶️ ⏭ 🔁 📜 ⏹)

### 🖼 UI
- Song **thumbnail cards** (blur background + cover + labels)
- Progress bar / duration / requested-by / queue position

### 🗄 Database (MongoDB)
- Personal **playlists**
- Per-chat **settings**
- Sudo users, blacklist chats, global bans
- Play counters and statistics

---

## 📁 Project Structure

```
MusicBot/
├── MusicBot/
│   ├── __init__.py          # bootstraps clients
│   ├── __main__.py          # `python3 -m MusicBot`
│   ├── session.py           # string-session generator
│   ├── core/
│   │   ├── bot.py           # BOT_TOKEN client
│   │   ├── userbot.py       # STRING_SESSION assistant
│   │   ├── calls.py         # PyTgCalls + queue engine
│   │   └── logger.py
│   ├── database/
│   │   ├── mongo.py
│   │   ├── sudo.py
│   │   ├── blacklist.py
│   │   ├── playlist.py
│   │   ├── stats.py
│   │   └── settings.py
│   ├── helpers/filters.py
│   ├── utils/
│   │   ├── downloader.py    # yt-dlp async wrapper
│   │   ├── thumbnail.py     # Pillow card generator
│   │   ├── keyboards.py
│   │   ├── permissions.py
│   │   └── formatters.py
│   └── plugins/
│       ├── start.py  ping.py  stats.py
│       ├── play.py   controls.py  queue.py
│       ├── vc.py     playlist.py  lyrics.py
│       ├── admin.py  broadcast.py system.py
├── config.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── railway.json
├── Procfile
├── runtime.txt
├── .env.sample
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & prepare
```bash
git clone https://github.com/<YOUR-USER>/MusicBot.git
cd MusicBot
cp .env.sample .env
# edit .env with your credentials
```

### 2. Generate STRING_SESSION
```bash
pip install pyrogram tgcrypto
python3 -m MusicBot.session
```
Paste the printed string into `STRING_SESSION` in `.env`.

### 3. Install & run locally
```bash
sudo apt install ffmpeg -y
pip install -r requirements.txt
python3 -m MusicBot
```

### 4. Docker
```bash
docker compose up -d --build
```

---

## 🚂 Deploy to Railway

1. Push this repo to your **GitHub** account.
2. Go to [Railway](https://railway.app) → **New Project → Deploy from GitHub**.
3. Select the repo. Railway auto-detects `railway.json` + `Dockerfile`.
4. Add environment variables from `.env.sample` in **Variables**.
5. Click **Deploy**. Done ✅

Because `railway.json` sets `restartPolicyType: ON_FAILURE`, the assistant will auto-reconnect if the process dies.

---

## 🔐 Environment Variables

| Name | Required | Description |
|------|----------|-------------|
| `API_ID` | ✅ | `my.telegram.org` |
| `API_HASH` | ✅ | `my.telegram.org` |
| `BOT_TOKEN` | ✅ | From `@BotFather` |
| `STRING_SESSION` | ✅ | Assistant login (see step 2) |
| `MONGO_URI` | ✅ | Mongo connection string |
| `OWNER_ID` | ✅ | Your Telegram id |
| `LOG_GROUP` | ⭕ | Chat id for startup logs |
| `SUPPORT_GROUP` | ⭕ | Support group link |
| `SUPPORT_CHANNEL` | ⭕ | Support channel link |
| `GENIUS_TOKEN` | ⭕ | Enables `/lyrics` |
| `DURATION_LIMIT_MIN` | ⭕ | Max track length (default 60) |
| `COMMAND_PREFIXES` | ⭕ | Default `"/,!"` |

---

## 🧪 How the assistant joins

1. When `/play` runs, the bot checks if the assistant is a member of the chat.
2. If not, the bot exports an invite link (needs admin) and instructs the assistant to `join_chat`.
3. On invite failures or missing rights, the user gets a helpful message.
4. If the assistant disconnects, Pyrogram + our retry loop bring it back online.

---

## 🖇 Contributing

PRs welcome! Please open an issue first to discuss changes.

## 📜 License

MIT © MusicBot Contributors
