# GHOST IMPERIUM PRO - Betting Scanner System

A comprehensive betting scanner system with multiple UI components and account management capabilities.

## 🚀 Quick Start

### Installation

1. Install Python 3.10+ and pip
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install Playwright browsers:
   ```bash
   playwright install
   ```

### Running the Application

The application provides a unified command-line interface to run different components:

```bash
# Show help
python main.py --help

# Run simple UI
python main.py --component simple_ui

# Run premium UI
python main.py --component premium_ui

# Run account manager
python main.py --component account_manager

# Run auth test
python main.py --component test_auth
```

## 📦 Components

### 1. Simple UI (`simple_ui.py`)
A lightweight, stable UI for basic account management and dashboard viewing.

**Features:**
- Account management panel
- Dashboard with key metrics
- Scanner interface
- Settings configuration

**Usage:**
```bash
python main.py --component simple_ui
```

### 2. Premium UI (`premium_ui.py`)
Advanced UI with professional design, real-time updates, and comprehensive features.

**Features:**
- Professional dashboard with live charts
- Real-time fork scanning
- Account management with authentication
- Bookmaker monitoring
- Socket.IO integration for live updates
- Status monitoring and notifications

**Usage:**
```bash
python main.py --component premium_ui
```

### 3. Account Manager (`account_manager.py`)
Backend system for managing betting accounts with encryption and authentication.

**Features:**
- Encrypted account storage
- Multi-bookmaker support (Marathonbet, Pinnacle, Fonbet)
- Automated login and balance checking
- Proxy support
- Account statistics and monitoring

**Usage:**
```bash
python main.py --component account_manager
```

### 4. Auth Test (`test_auth.py`)
Testing utility for validating authentication with bookmakers.

**Features:**
- Marathonbet authentication testing
- Screenshot debugging
- Error reporting and analysis

**Usage:**
```bash
python main.py --component test_auth
```

## 🔧 Configuration

### API Integration
The Premium UI connects to a backend API server:
- Default API URL: `http://localhost:5000`
- Socket.IO for real-time updates
- REST endpoints for account management

### Account Setup
1. Use the account manager to add betting accounts
2. Support for multiple bookmakers:
   - Marathonbet
   - Pinnacle
   - Fonbet
   - Olimp
   - Bet365
   - Betwinner

3. Optional proxy configuration for each account

### Security
- Account passwords are encrypted using Fernet
- AES encryption for sensitive data
- Secure storage in JSON format

## 🎨 UI Features

### Premium UI Highlights
- **Professional Design**: Modern dark theme with custom colors
- **Real-time Updates**: Live fork detection and status monitoring
- **Interactive Charts**: Profit tracking and bank distribution
- **Status Indicators**: System health and connection status
- **Toast Notifications**: User-friendly feedback system

### Dashboard Metrics
- Total bank balance
- Active forks count
- Profit tracking
- ROI calculations
- Bookmaker performance

## 🛠️ Development

### Adding New Bookmakers
1. Create a new auth engine class inheriting from `BaseAuthEngine`
2. Implement the `login()` and `check_balance()` methods
3. Add the engine to the `AuthManager` engines dictionary
4. Update the UI to support the new bookmaker

### Customizing UI
- Colors are defined in the `Colors` class
- Components can be extended or modified
- Custom widgets available for advanced features

## 📋 Requirements

### Python Dependencies
- `customtkinter` - Modern UI framework
- `playwright` - Browser automation
- `cryptography` - Encryption
- `requests` - HTTP client
- `python-socketio` - Real-time communication

### System Requirements
- Windows 10+ or Linux/macOS
- Python 3.10+
- 4GB RAM minimum
- Internet connection for bookmaker access

## 🔍 Troubleshooting

### Common Issues

1. **Playwright not installed**:
   ```bash
   playwright install
   ```

2. **Missing dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Account login failures**:
   - Check credentials
   - Verify proxy settings
   - Review debug screenshots

4. **UI not loading**:
   - Check Python version
   - Verify customtkinter installation

### Debug Mode
Run components with debug flag for detailed logging:
```bash
python main.py --component simple_ui --debug
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review debug logs
- Create an issue with detailed information

---

**⚠️ Legal Notice**: This software is for educational purposes only. Users are responsible for complying with all applicable laws and terms of service of betting providers.