# Luk-chan Discord Bot 🤖

A Discord bot for the **LUK.GG** gaming community, designed to enhance user experience with welcome messages, member management, and community features.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Discord.py](https://img.shields.io/badge/Discord.py-2.6.3+-blue?logo=discord)
![License](https://img.shields.io/badge/License-MIT-green)

## 🌟 Features

- **Welcome System**: Automated welcome messages for new members
- **Server Boost Recognition**: Special messages for server boosters
- **Role Management**: Automated role assignment based on guild membership
- **Interactive Components**: Modern Discord UI components and buttons
- **Modular Architecture**: Extensible cog-based system
- **Custom Emojis & Styling**: Branded visual elements for LUK.GG

## 🚀 Quick Start

### Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) for local development
- Python 3.12 (uv can install it automatically)
- Discord bot token and a MongoDB connection URI

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/luk-gg/Luk-chan.git
   cd Luk-chan
   ```

2. **Install dependencies**

   ```bash
   uv sync --locked
   ```

3. **Configure environment**

   ```bash
   cp .env.example .env
   # Edit .env and set TOKEN and MONGO_URI
   ```

4. **Run the bot**

   ```bash
   uv run --locked python main.py
   ```

For container deployments, see [Docker Support](#-docker-support).

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
TOKEN=your_discord_bot_token_here
MONGO_URI=mongodb://localhost:27017
API_URL=https://api.luk.gg
GUILD_ID=862600196704829440
```

### Settings

The bot configuration is managed through `src/_settings.py`:

- **TOKEN**: Discord bot token (required)
- **MONGO_URI**: MongoDB connection URI reachable from the bot (required)
- **API_URL**: LUK.GG API endpoint
- **GUILD_ID**: Target Discord server ID

## 🏗️ Architecture

### Project Structure

```t
src/
├── bot.py              # Main bot class
├── cogs/               # Bot extensions
│   ├── commands/       # Slash and text commands
│   ├── events/         # Event handlers
│   └── handlers/       # Command handlers
├── components/         # Discord UI components
├── _channels.py        # Channel configurations
├── _colors.py          # Brand colors
├── _emojis.py          # Custom emojis
├── _logging.py         # Logging setup
└── _settings.py        # Configuration
```

### Core Components

- **LukChan Bot Class**: Main bot instance with custom intents
- **Cog System**: Modular extensions for commands and events
- **Welcome System**: Automated greeting for new members
- **Boost Detection**: Recognition system for server boosters
- **UI Components**: Modern Discord layout views and buttons

## 🔧 Development

### Adding New Features

1. **Create a new cog** in `src/cogs/commands/` or `src/cogs/events/`
2. **Implement the setup function** for automatic loading
3. **Add UI components** in `src/components/` if needed
4. **Test locally** with `uv run --locked python main.py`

### Code Quality

The project uses **Ruff** for linting and formatting:

```bash
# Install dependencies, including Ruff
uv sync --locked

# Run linting
uv run --locked ruff check src/

# Format code
uv run --locked ruff format src/
```

When you change dependencies in `pyproject.toml`, run `uv lock` and commit both `pyproject.toml` and `uv.lock` so the Docker build uses the updated lockfile.

## 🎮 LUK.GG Community

This bot is specifically designed for the **LUK.GG** gaming community:

- **Website**: [luk.gg](https://luk.gg)
- **Guild**: Bapharia
- **Focus**: Theorycrafting, guides, and gaming resources
- **Community**: Players of all skill levels welcome

### Guild Roles

- 🎯 **Guest**: Non-guild members
- ⭐ **Initiate/Ascendant/VIP**: Guild members by activity level
- 👑 **Staff**: Moderators and administrators
- 🚀 **Legend**: Server boosters
- 🤖 **Null**: Bot accounts

## 📋 Commands

### Owner Commands

- `!cv2` - Test component views (owner only)

### Automatic Features

- Welcome messages on member join
- Server boost recognition
- Role assignment based on guild membership
- Interactive help and information panels

## 🐳 Docker Support

The Dockerfile uses the official image with Python 3.12 and uv preinstalled. The build installs production dependencies from `uv.lock`, and the container starts `main.py` as a non-root user.

### Build Image

```bash
docker build -t luk-chan .
```

### Run Container

```bash
docker run -d --name luk-chan --env-file .env luk-chan
```

### Docker Compose

```bash
# Start services
docker compose up -d --build

# View logs
docker compose logs -f

# Stop services
docker compose down
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guidelines
- Use type hints for all functions
- Write descriptive commit messages
- Test your changes locally
- Update documentation as needed

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Gabriel Nobrega**

- [Email](gabrieltkdnobrega63@gmail.com)
- [GitHub](https://github.com/biellSilva)

## 🙏 Acknowledgments

- **LUK.GG Community** for inspiration and feedback
- **Discord.py** developers for the amazing library
- **Python** community for excellent tooling and resources

---

_Built with ❤️ for the LUK.GG gaming community_
