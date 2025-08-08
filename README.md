# 🎙️ Torio TTS Simple - Professional Text-to-Speech System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![TTS](https://img.shields.io/badge/TTS-Coqui-green.svg)](https://github.com/coqui-ai/TTS)

A **professional-grade Text-to-Speech system** designed for content creators, YouTubers, and developers who need high-quality Spanish audio generation with **perfect voice tone preservation** and **real-time queue management**.

## ✨ Key Features

- 🎯 **Professional Spanish TTS** - High-quality voice synthesis using Coqui TTS
- ⚡ **TURBO Mode** - Optimized processing with native model parameters
- 🎵 **Perfect Tone Preservation** - Natural speed control without pitch distortion
- 📋 **Real Queue System** - Process multiple scripts sequentially without interruption
- 📥 **Automatic Downloads** - Files download automatically when ready
- 🎛️ **Speed Control** - 7 speed options (30% to 100%) with natural voice
- 🔄 **Real-time Progress** - Visual progress bars and status updates
- 🧹 **Memory Management** - Automatic cleanup of orphaned jobs and files
- 🌐 **Web Interface** - Clean, responsive UI for easy use
- 🚀 **One-Click Setup** - Automated installation and configuration

## 🎬 Perfect for Content Creators

- **YouTube Narration** - Generate professional voiceovers
- **Podcast Production** - Create consistent audio content
- **Educational Content** - Clear, natural-sounding explanations
- **Audiobook Creation** - Long-form content with perfect quality
- **Language Learning** - Adjustable speed for comprehension

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/toriotools/Torio-TTS-Simples.git
cd Torio-TTS-Simples
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup System (First Time Only)
```bash
python setup.py
```

### 4. Launch the System
**Option 1: One-Click Launch (Windows)**
```bash
# Double-click: 🚀 INICIAR TTS.bat
```

**Option 2: Command Line**
```bash
python start_turbo.py
```

### 5. Access the Interface
Open your browser and go to: **http://127.0.0.1:9000**

## 🎛️ How to Use

1. **Enter Script Name** - Identify your project
2. **Paste Spanish Text** - Your content to convert
3. **Choose Speed** - Select from 30% (very slow) to 100% (normal)
4. **Click "🚀 Generate Audio"** - Add to processing queue
5. **Wait for Processing** - Watch real-time progress
6. **Automatic Download** - File downloads when ready

## 🔧 System Architecture

```
┌─────────────────┐    ┌──────────────┐    ┌─────────────────┐
│   Web Interface │───▶│ Queue Manager│───▶│ TTS Processor   │
└─────────────────┘    └──────────────┘    └─────────────────┘
                              │                       │
                              ▼                       ▼
                       ┌──────────────┐    ┌─────────────────┐
                       │   Database   │    │ Audio Files     │
                       └──────────────┘    └─────────────────┘
```

## ⚡ TURBO Mode Optimizations

- **Native Speed Parameters** - Uses model's built-in speed control
- **Larger Text Chunks** - Processes 800-1000 characters per block
- **Model Caching** - Loads TTS model once and reuses
- **Direct Processing** - Small texts processed without chunking
- **Optimized Audio Export** - Faster file operations

## 🎵 Voice Quality Features

### Speed Control Options
- **30% - Very Slow** - Perfect for language learning
- **40% - Slow** - Ideal for educational content
- **50% - Normal Slow** - Great for narration (default)
- **60% - Moderate** - Good for presentations
- **70% - Slightly Slow** - Natural conversation pace
- **80% - Almost Normal** - Quick but clear
- **100% - Original Speed** - Model's natural pace

### Technical Excellence
- **Native Model Parameters** - No post-processing distortion
- **Tone Preservation** - Maintains natural voice characteristics
- **Professional Quality** - Studio-grade audio output
- **Consistent Results** - Reliable voice across all speeds

## 📋 Queue Management

### Real Queue System
- **Sequential Processing** - Jobs never interrupt each other
- **Position Tracking** - See your place in line
- **Real-time Updates** - Live status for all jobs
- **Automatic Progression** - Next job starts when current finishes

### Smart Memory Management
- **Orphan Cleanup** - Removes stuck jobs automatically
- **File Management** - Cleans temporary files
- **History Control** - Manual cleanup for storage management
- **Performance Optimization** - Keeps system running smoothly

## 🛠️ Configuration Options

### Environment Variables
Create a `.env` file for custom settings:
```env
TTS_HOST=127.0.0.1          # Server host
TTS_PORT=0                  # Auto-detect free port
REDIS_URL=redis://localhost:6379/0
TTS_DEBUG=false
```

### Network Access
```bash
# For local network access
python configure.py
# Choose option 2: Network access (0.0.0.0)
```

## 📁 Project Structure

```
├── 🚀 INICIAR TTS.bat      # One-click launcher (Windows)
├── app_turbo.py            # Main FastAPI application
├── queue_manager.py        # Real queue system
├── tts_processor.py        # TTS processing logic
├── database.py             # SQLite database management
├── config.py               # Configuration management
├── setup.py                # Initial system setup
├── start_turbo.py          # TURBO mode launcher
├── templates/
│   └── index.html          # Web interface
├── output/                 # Generated audio files
├── temp/                   # Temporary processing files
└── requirements.txt        # Python dependencies
```

## 🔍 Troubleshooting

### Common Issues

**Redis Connection Error**
```bash
# Windows: Install Redis via Chocolatey
choco install redis-64

# Linux: Install Redis
sudo apt install redis-server
sudo systemctl start redis

# Mac: Install Redis
brew install redis
brew services start redis
```

**FFmpeg Not Found**
```bash
# Windows: Install FFmpeg
choco install ffmpeg

# Linux: Install FFmpeg
sudo apt install ffmpeg

# Mac: Install FFmpeg
brew install ffmpeg
```

**Model Download Issues**
- Ensure stable internet connection
- Run `python setup.py` to download models
- Check firewall settings

### Performance Tips

- **Use SSD storage** for faster file operations
- **Close unnecessary programs** for more resources
- **Use shorter texts** (under 1000 chars) for fastest processing
- **Choose higher speeds** (70-100%) for quicker generation

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/amazing-feature`)
3. **Commit your changes** (`git commit -m 'Add amazing feature'`)
4. **Push to the branch** (`git push origin feature/amazing-feature`)
5. **Open a Pull Request**

### Development Setup
```bash
git clone https://github.com/toriotools/Torio-TTS-Simples.git
cd Torio-TTS-Simples
pip install -r requirements.txt
python setup.py
python start_turbo.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Support This Project

**Torio TTS Simple** is completely **free and open-source**. If this tool helps you create amazing content, consider supporting its development and maintenance:

[![Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/toriotools)

Your support helps us:
- 🔧 **Maintain and improve** the system
- 🆕 **Add new features** and models
- 🐛 **Fix bugs** and optimize performance
- 📚 **Create better documentation**
- 🌍 **Keep it free** for everyone

## 🌟 Star This Project

If you find **Torio TTS Simple** useful, please give it a ⭐ on GitHub! It helps others discover this tool and motivates us to keep improving it.

## 📞 Contact & Community

- **GitHub Issues**: [Report bugs or request features](https://github.com/toriotools/Torio-TTS-Simples/issues)
- **Discussions**: [Join the community](https://github.com/toriotools/Torio-TTS-Simples/discussions)
- **Ko-fi**: [Support the project](https://ko-fi.com/toriotools)

---

**Made with ❤️ by [Torio Tools](https://ko-fi.com/toriotools)**

*Empowering content creators with professional-grade, free TTS technology.*