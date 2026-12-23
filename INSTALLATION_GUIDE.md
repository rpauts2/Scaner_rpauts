# 👻 GHOST IMPERIUM v1.0 - Installation Guide

## 📋 System Requirements

### Minimum Requirements
- **OS**: Windows 10/11 (64-bit)
- **Python**: 3.9 or higher
- **RAM**: 4 GB minimum, 8 GB recommended
- **Storage**: 2 GB free space
- **Internet**: Stable broadband connection

### Recommended Requirements
- **OS**: Windows 11 (64-bit)
- **Python**: 3.11 or higher
- **RAM**: 16 GB
- **Storage**: 10 GB free space (for logs and data)
- **Internet**: High-speed fiber connection
- **Proxy**: Premium rotating proxy service

---

## 🚀 Installation Methods

### Method 1: Automatic Installation (Recommended)

1. **Download** the project files
2. **Run** `setup_production.bat` as Administrator
3. **Wait** for installation to complete (5-10 minutes)
4. **Run** `RUN_SYSTEM.bat` to start

### Method 2: Manual Installation

#### Step 1: Install Python

```bash
# Download Python 3.11+ from https://www.python.org/downloads/
# During installation, check "Add Python to PATH"

# Verify installation
python --version
pip --version
```

#### Step 2: Create Virtual Environment

```bash
# Navigate to project directory
cd path/to/ghost_imperium

# Create virtual environment
python -m venv ghost_env

# Activate virtual environment
# Windows:
ghost_env\Scripts\activate.bat
# Linux/Mac:
source ghost_env/bin/activate
```

#### Step 3: Install Dependencies

```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

#### Step 4: Create Directory Structure

```bash
# Create necessary directories
mkdir data
mkdir data\logs
mkdir data\sessions
mkdir data\debug
mkdir backend
mkdir backend\bonus
```

#### Step 5: Configure Environment

```bash
# Copy example configuration
copy .env.example .env

# Edit configuration (optional)
notepad .env
```

#### Step 6: Test Installation

```bash
# Run comprehensive tests
python test_production.py

# Test specific components
python -c "import flask; print('Flask OK')"
python -c "from backend.bonus.optimized_bonus_system import bonus_db; print('Bonus System OK')"
```

---

## 🔧 Configuration

### Environment Variables (.env)

```env
# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=0

# API Server
API_HOST=0.0.0.0
API_PORT=5000

# Logging
LOG_LEVEL=INFO
LOG_FILE=data/logs/ghost_imperium.log

# Security
# ENCRYPTION_KEY=your_custom_key_here

# Bonus System
BONUS_ENABLED=true
BONUS_AUTO_OPTIMIZE=true

# Scanner Settings
SCAN_INTERVAL=5
MAX_FORKS_PER_MINUTE=10
MIN_PROFIT_PERCENT=1.0
```

### Proxy Configuration

For best results, use premium rotating proxies:

```env
PROXY_TYPE=http
PROXY_HOST=proxy.example.com
PROXY_PORT=8080
PROXY_USERNAME=your_username
PROXY_PASSWORD=your_password
```

---

## 🖥️ Building Executable

### Automatic Build

```bash
# Run the build script
python build_exe.py
```

### Manual Build

```bash
# Install PyInstaller
pip install pyinstaller

# Create spec file
pyi-makespec --onefile --windowed premium_ui.py

# Build executable
pyinstaller ghost_imperium.spec

# Find executable in dist/ folder
```

### Creating Installer (NSIS)

1. Install NSIS from https://nsis.sourceforge.io/
2. Right-click `installer.nsi` → "Compile NSIS Script"
3. Distribute the generated `GHOST_IMPERIUM_PRO_Installer.exe`

---

## 🧪 Testing

### Run All Tests

```bash
python test_production.py
```

### Test Individual Components

```bash
# Test imports
python -c "import flask; import customtkinter; import playwright; print('All imports OK')"

# Test bonus system
python -c "from backend.bonus.optimized_bonus_system import bonus_db, bonus_optimizer; print(f'Bonus DB: {len(bonus_db.get_all_bonuses())} bookmakers')"

# Test account manager
python -c "from account_manager import AccountDatabase; db = AccountDatabase(); print('Account manager OK')"

# Test API server
python backend/api_server.py
# Then in another terminal:
curl http://localhost:5000/api/health
```

---

## 🐛 Troubleshooting

### Issue: Python not found

**Solution:**
```bash
# Add Python to PATH manually
set PATH=%PATH%;C:\Python311;C:\Python311\Scripts

# Or reinstall Python with "Add to PATH" checked
```

### Issue: pip install fails

**Solution:**
```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Install with no cache
pip install --no-cache-dir -r requirements.txt

# Or install packages individually
pip install flask flask-cors flask-socketio customtkinter
```

### Issue: Playwright browser not found

**Solution:**
```bash
# Reinstall Playwright
pip uninstall playwright
pip install playwright

# Install browsers
playwright install chromium

# Or install all browsers
playwright install
```

### Issue: Port 5000 already in use

**Solution:**
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process (replace PID with actual number)
taskkill /PID 1234 /F

# Or change port in .env
API_PORT=5001
```

### Issue: Import errors

**Solution:**
```bash
# Activate virtual environment
ghost_env\Scripts\activate.bat

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python path
python -c "import sys; print(sys.path)"
```

### Issue: Permission denied

**Solution:**
```bash
# Run as Administrator
# Right-click → "Run as administrator"

# Or fix permissions
icacls . /grant Users:F /T
```

---

## 📊 Performance Optimization

### For Low-End Systems

1. **Reduce scan interval** in `.env`:
   ```env
   SCAN_INTERVAL=10
   MAX_FORKS_PER_MINUTE=5
   ```

2. **Disable animations** in UI:
   - Edit `premium_ui.py`
   - Set `ANIMATIONS_ENABLED = False`

3. **Use lightweight mode**:
   ```bash
   python simple_ui.py  # Instead of premium_ui.py
   ```

### For High-End Systems

1. **Increase scan speed** in `.env`:
   ```env
   SCAN_INTERVAL=2
   MAX_FORKS_PER_MINUTE=20
   ```

2. **Enable parallel processing**:
   - System automatically uses multiple cores

3. **Use SSD storage** for faster data access

---

## 🔒 Security Best Practices

1. **Never share** `data/.key` file
2. **Use strong passwords** for bookmaker accounts
3. **Enable 2FA** where possible
4. **Use premium proxies** for anonymity
5. **Regularly update** dependencies
6. **Monitor logs** for suspicious activity
7. **Backup data** regularly

---

## 📞 Support

### Documentation
- `README_PRODUCTION.md` - Full documentation
- `QUICK_START.md` - Quick start guide
- `http://localhost:5000/api/health` - API status

### Logs
- `data/logs/` - System logs
- `data/debug/` - Debug screenshots

### Testing
```bash
# Full system test
python test_production.py

# API test
curl http://localhost:5000/api/health

# Bonus system test
python -c "from backend.bonus.optimized_bonus_system import bonus_db; print(len(bonus_db.get_all_bonuses()))"
```

---

## ✅ Installation Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Playwright browsers installed
- [ ] Directory structure created
- [ ] Environment configured
- [ ] Tests passed
- [ ] API server starts
- [ ] UI launches successfully
- [ ] Accounts added
- [ ] Scanner tested
- [ ] Bonus system verified

---

**🎉 Installation Complete!**

Your GHOST IMPERIUM system is now ready for production use.

Next steps:
1. Add your bookmaker accounts
2. Configure proxies (recommended)
3. Start the scanner
4. Monitor and optimize

**Good luck and profitable betting!** 💰