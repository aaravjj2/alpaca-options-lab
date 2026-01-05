# alpaca-options-lab

This repository contains the Alpaca Options Lab project — trading, data loading,
analysis, and research utilities for options strategies and integrations.

Quick start

- Initialize locally (already done):

```bash
git init
git branch -M main
git add .
git commit -m "Initial commit"
```

- To create a remote GitHub repo and push (recommended):

If you have the GitHub CLI (`gh`) installed and authenticated:

```bash
gh repo create alpaca-options-lab --public --source=. --remote=origin --push
```

Or create a repo on GitHub manually and then:

```bash
git remote add origin <git@github.com:USERNAME/alpaca-options-lab.git>
git push -u origin main
```

Notes

- This repo includes a `.gitignore` which excludes `.env` and other sensitive files.
- Repository name on GitHub cannot contain spaces; the repo name used here is `alpaca-options-lab`.
# 🦙 Alpaca Options Lab

A production-ready, self-healing options trading dashboard built with Dash/Plotly.

## 🚀 Quick Start

```bash
# Navigate to the lab folder
cd alpaca-options-lab

# Install dependencies
pip install -r requirements.txt

# Copy environment template and add your API keys
cp .env.example .env
# Edit .env with your API keys

# Run the dashboard
python run.py
```

Then open **http://localhost:8053** in your browser.

## 📊 Workspaces

The dashboard is organized into 4 main workspaces:

### 1. 📡 Scanner Workspace
- **Hype Gauges**: Real-time sentiment scores from multiple sources
- **News Feed**: Live headlines from FinViz, NewsAPI, StockTwits
- **Pattern Detection**: Technical pattern recognition overlays
- **Whale Activity**: Large trade detection stream

### 2. 📊 Strategy Workspace
- **Options Chain Viewer**: Real-time bid/ask, Greeks, IV
- **Greeks Calculator**: Delta, Gamma, Theta, Vega analysis
- **IV Surface**: 3D implied volatility visualization
- **Strategy Builder**: Iron Condors, Spreads, Straddles
- **AI Recommendations**: ML-powered trade suggestions
- **Max Pain Calculator**: Open interest analysis

### 3. ⚙️ Command Workspace
- **Position Tracker**: Live P&L, Greeks exposure
- **Risk Dashboard**: Portfolio risk metrics, scenarios
- **Options Flow**: Unusual activity detection
- **Trade Operations**: Order management, alerts

### 4. 🔧 Admin Workspace
- **System Health**: API status indicators
- **Circuit Breaker Status**: Self-healing data layer stats
- **Math Integrity**: Golden Vector test results
- **Log Viewer**: Live system logs

## 🔑 API Keys Required

Create a `.env` file with the following keys:

```env
# Required: Alpaca Trading API
APCA_API_KEY_ID=your_key_here
APCA_API_SECRET_KEY=your_secret_here

# Optional: Enhanced Data Sources
FINNHUB_API_KEY=your_finnhub_key
NEWSAPI_KEY=your_newsapi_key
TIINGO_API_KEY=your_tiingo_key
```

Get your free API keys:
- **Alpaca**: https://alpaca.markets (Paper trading is free!)
- **Finnhub**: https://finnhub.io (Free tier available)
- **NewsAPI**: https://newsapi.org (Free for development)

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+K` | Open Command Palette |
| `Ctrl+1` | Scanner Workspace |
| `Ctrl+2` | Strategy Workspace |
| `Ctrl+3` | Command Workspace |
| `Ctrl+4` | Admin Workspace |
| `Ctrl+R` | Refresh Data |
| `?` | Show Help |

## 🛡️ Self-Healing Features

The dashboard includes production-grade reliability features:

- **Circuit Breakers**: Auto-disable failing APIs after 3 failures
- **Fallback Chains**: FinViz → NewsAPI → Mock data
- **Golden Vector Tests**: Math integrity verification at startup
- **Comprehensive Logging**: Colored console + rotating file logs

## 📁 Project Structure

```
alpaca-options-lab/
├── run.py                 # Main entry point
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── README.md             # This file
│
├── src/                  # Source code
│   ├── engines/          # Data engines (news, AI, sentiment)
│   ├── services/         # Business logic services
│   ├── config/           # Configuration & logging
│   ├── utils/            # Utility functions
│   └── ui/               # UI components
│       ├── layouts/      # Workspace layouts
│       ├── callbacks/    # Dash callbacks
│       ├── components/   # Reusable components
│       ├── forecast/     # ML forecasting UI
│       ├── tradeops/     # Trade operations UI
│       └── research/     # Backtesting UI
│
├── assets/               # Static assets
│   ├── css/              # Stylesheets
│   └── js/               # JavaScript files
│
├── tests/                # Test suites
│   ├── unit/             # Unit tests
│   └── e2e/              # End-to-end tests
│
└── docs/                 # Documentation
```

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/

# Run golden vector tests only
python -c "from src.config.golden_vectors import run_startup_checks; run_startup_checks()"

# Run end-to-end browser tests
pytest tests/e2e/ --headed
```

## 🐳 Docker Support (Coming Soon)

```bash
docker build -t alpaca-options-lab .
docker run -p 8053:8053 --env-file .env alpaca-options-lab
```

## 📝 License

MIT License - See LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

- **Issues**: GitHub Issues
- **Documentation**: See `/docs` folder
- **API Docs**: https://alpaca.markets/docs

---

Built with ❤️ using Dash, Plotly, and Alpaca API

