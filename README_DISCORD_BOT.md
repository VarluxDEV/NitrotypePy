```markdown
# Nitrotype Discord Bot

A Discord bot that allows users to login to their Nitrotype accounts and manage them directly from Discord.

## Features

✅ **User Authentication** - Login with your Nitrotype credentials
✅ **Session Management** - Persistent sessions stored locally
✅ **Account Info** - View your account statistics
✅ **Slash Commands** - Modern, easy-to-use interface
✅ **Ephemeral Messages** - All responses are private to the user
✅ **Error Handling** - User-friendly error messages

## Prerequisites

- Python 3.10 or higher
- Discord Bot Token (from Discord Developer Portal)
- A Discord server where you can add the bot

## Installation

### 1. Clone/Download the Repository

```bash
git clone https://github.com/VarluxDEV/NitrotypePy.git
cd NitrotypePy
git checkout discord-bot-integration
```

### 2. Create Virtual Environment (Recommended)

```bash
# On Linux/Mac
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application"
3. Name your bot and click "Create"
4. Go to "Bot" tab and click "Add Bot"
5. Under TOKEN, click "Copy"
6. Go to "OAuth2" > "URL Generator"
7. Select scopes: `bot`, `applications.commands`
8. Select permissions: `Send Messages`, `Embed Links`, `Read Messages/View Channels`
9. Copy the generated URL and open it in your browser to add the bot to your server

### 5. Configure Environment

```bash
# Copy the example .env file
cp .env.example .env

# Edit .env and add your Discord Bot Token
# On Linux/Mac
nano .env

# On Windows
notepad .env
```

Add your token:
```
DISCORD_BOT_TOKEN=your_bot_token_here
```

### 6. Run the Bot

```bash
python main.py
```

You should see:
```
==================================================
🤖 Nitrotype Discord Bot
==================================================
✅ Bot is starting...
💡 Tip: Use /start <username> <password> to login
==================================================
```

## Commands

### `/start <username> <password>`
Login to your Nitrotype account

**Usage:**
```
/start myusername mypassword
```

**Response:**
```
✅ Successfully logged in as `myusername`
```

### `/logout`
Logout from your Nitrotype account

**Usage:**
```
/logout
```

**Response:**
```
✅ Logged out from `myusername`
```

### `/account_info`
View your Nitrotype account information

**Usage:**
```
/account_info
```

**Response:**
```
📊 Account Information
Username: myusername
Experience: 12,345
Races: 234
Level: 15
```

### `/login_status`
Check if you're logged in

**Usage:**
```
/login_status
```

**Response:**
```
✅ Logged In
Username: myusername
Login Time: 2024-05-17T12:30:00
```

## Configuration

### Environment Variables

Edit `.env` to customize:

```env
# Required
DISCORD_BOT_TOKEN=your_token_here

# Optional
BOT_PREFIX=/
DEBUG=false
```

### Session Storage

Sessions are stored in `data/sessions.json`. This file is automatically created and updated.

**⚠️ Security Note:** Passwords are stored in plaintext. For production use, consider:
- Encrypting passwords using `cryptography` library
- Using environment variables per user
- Implementing OAuth2 flow instead of storing credentials

## Running as a Service

### Linux (systemd)

Create `/etc/systemd/system/nitrotype-bot.service`:

```ini
[Unit]
Description=Nitrotype Discord Bot
After=network.target

[Service]
Type=simple
User=bot_user
WorkingDirectory=/path/to/NitrotypePy
Environment="PATH=/path/to/NitrotypePy/venv/bin"
ExecStart=/path/to/NitrotypePy/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then run:
```bash
sudo systemctl daemon-reload
sudo systemctl enable nitrotype-bot
sudo systemctl start nitrotype-bot
```

Monitor logs:
```bash
sudo journalctl -u nitrotype-bot -f
```

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Name: "Nitrotype Discord Bot"
4. Trigger: At startup
5. Action: Start a program
   - Program: `C:\path\to\NitrotypePy\venv\Scripts\python.exe`
   - Arguments: `main.py`
   - Start in: `C:\path\to\NitrotypePy`
6. Click Finish

## Troubleshooting

### Bot doesn't respond to commands

1. Verify bot token is correct in `.env`
2. Check bot has permissions in your Discord server
3. Make sure bot has "Send Messages" and "Embed Links" permissions
4. Run `/` to see if commands appear

### "DISCORD_BOT_TOKEN not set" error

1. Create `.env` file in the repo root
2. Add: `DISCORD_BOT_TOKEN=your_token_here`
3. Save and restart the bot

### Import errors

```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Or
pip install discord.py python-dotenv NitrotypePy
```

### "Invalid credentials" on login

1. Double-check your Nitrotype username and password
2. Make sure NitrotypePy library is properly installed
3. Check if Nitrotype API is working (visit nitrotype.com)

### Sessions not persisting

1. Check if `data/` directory exists and is writable
2. Verify `data/sessions.json` has correct permissions
3. Check for error messages in bot logs

## Security Considerations

⚠️ **Important:**
- Never share your bot token
- Keep `.env` file out of version control (already in `.gitignore`)
- Passwords are stored in plaintext in `data/sessions.json`
- For sensitive deployments, encrypt credentials before storage
- Use HTTPS/TLS for any API communications

## Advanced Usage

### Custom Session Timeout

Edit `bot/nitrotype_manager.py` to add session expiration:

```python
async def validate_session(self, discord_user_id: int) -> bool:
    """Check if session is still valid"""
    session = self.get_session(discord_user_id)
    if not session:
        return False
    
    # Add timeout logic here
    return True
```

### Add More Commands

To add new commands, edit `bot/discord_bot.py`:

```python
@bot.tree.command(name="mycommand", description="My command description")
async def my_command(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    # Your code here
    await interaction.followup.send("Response", ephemeral=True)
```

### Database Storage

For production, consider using SQLite or PostgreSQL instead of JSON:

```python
import sqlite3

class DatabaseSessionManager(NitrotypSessionManager):
    def __init__(self, db_path: str = "data/sessions.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                discord_id INTEGER PRIMARY KEY,
                username TEXT,
                password TEXT,
                login_time TEXT
            )
        """)
        conn.commit()
        conn.close()
```

## Support

For issues or questions:
1. Check this README
2. Review error messages
3. Check bot logs in console
4. Open an issue on GitHub

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

**Made with ❤️ for Nitrotype fans**
```
