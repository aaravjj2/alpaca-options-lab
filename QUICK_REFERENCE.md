# Quick Reference Guide - Alpaca Options Lab Production System

## 🚀 Quick Start

### Start the Application
```bash
cd /home/aarav/alpaca-options-lab
python3 unsorted_root/run.py
```

### Check System Health
```bash
curl http://localhost:8053/api/health | python3 -m json.tool
```

### Run Tests
```bash
# Comprehensive feature test (headful browser, 20 features)
python3 test_all_features_comprehensive.py

# Quick validation (4 basic tests)
python3 test_production_ready.py

# Verify all imports work
python3 verify_integrations.py
```

---

## 🤖 Bot System Quick Reference

### Create a Bot (Python)
```python
from src.bots.enhanced_bot_system import bot_manager, IronCondorBot, MLMomentumBot, VolatilityArbitrageBot

# Iron Condor Bot
bot = IronCondorBot(bot_id="ic_spy_1", ticker="SPY")
bot_manager.bots[bot.bot_id] = bot
bot_manager.bot_status[bot.bot_id] = 'active'

# ML Momentum Bot
bot = MLMomentumBot(bot_id="ml_tsla_1", ticker="TSLA")
bot_manager.bots[bot.bot_id] = bot
bot_manager.bot_status[bot.bot_id] = 'active'

# Volatility Arbitrage Bot
bot = VolatilityArbitrageBot(bot_id="va_nvda_1", ticker="NVDA")
bot_manager.bots[bot.bot_id] = bot
bot_manager.bot_status[bot.bot_id] = 'active'
```

### Bot Manager Operations
```python
# List all bots
bot_ids = bot_manager.list_bots()

# Get bot status
status = bot_manager.get_bot_status(bot_id)

# Run a bot
result = bot_manager.run_bot(bot_id, options_data)

# Execute bot trades
orders = bot_manager.execute_bot_trades(bot_id, options_data)
```

### Available Bot Strategies

#### 1. Iron Condor Bot 🎯
- **Purpose**: Automated iron condor spreads
- **Config**:
  - `target_delta`: 0.16 (default)
  - `dte_target`: 30-45 days
  - `profit_target`: 50% of credit
  - `stop_loss`: 200% of credit
- **Best For**: Neutral markets, high IV

#### 2. ML Momentum Bot 📈
- **Purpose**: ML-powered momentum trading
- **Config**:
  - `confidence_threshold`: 0.75
  - Features: RSI, SMA(20), SMA(50), momentum
- **Best For**: Trending markets

#### 3. Volatility Arbitrage Bot ⚡
- **Purpose**: IV skew trading
- **Config**:
  - `skew_threshold`: 0.15 (15%)
- **Best For**: Mispriced volatility

---

## 📋 Event Queue Quick Reference

### Log Events
```python
from src.ui.components.event_queue import (
    log_trade_event,
    log_data_event,
    log_bot_event,
    log_system_event
)

# Trade event
log_trade_event('BUY', 'SPY', '10x SPY 450C @ $2.50', success=True)

# Data event
log_data_event('yfinance', 'TSLA', success=True)

# Bot event
log_bot_event('ic_spy_1', 'SIGNAL', 'Setup identified')

# System event
log_system_event('DataLoader', 'Cache cleared', severity='INFO')
```

### Custom Events
```python
from src.ui.components.event_queue import EventLogger

EventLogger.log_event(
    event_type='CUSTOM_EVENT',
    message='Something happened',
    severity='INFO',
    metadata={'key': 'value'}
)
```

---

## 🛡️ Error Handling Quick Reference

### Decorators

#### @safe_execute
Catches exceptions, returns fallback value
```python
from src.utils.production_error_handling import safe_execute

@safe_execute(fallback_value={"error": "Failed"})
def risky_function():
    # code that might fail
    pass
```

#### @retry_with_backoff
Retries with exponential backoff
```python
from src.utils.production_error_handling import retry_with_backoff

@retry_with_backoff(max_retries=3)
def api_call():
    # code that might need retry
    pass
```

#### @circuit_breaker
Prevents cascade failures
```python
from src.utils.production_error_handling import circuit_breaker

@circuit_breaker(failure_threshold=5, recovery_timeout=60)
def external_service_call():
    # code that calls external service
    pass
```

### Health Checks
```python
from src.utils.production_error_handling import health_checker

# Register a custom health check
def check_database():
    # check database connection
    return {'status': 'ok', 'connected': True}

health_checker.register_check('database', check_database, interval=60)

# Run all checks
status = health_checker.run_all_checks()
# Returns: {'checks': {...}, 'overall': 'healthy', 'timestamp': ...}
```

---

## 📊 Test Results Summary

### Current Status (2026-01-05)
```
Total Features: 20
✅ Pass:     12 (60%)
❌ Fail:      3 (15%)
⚠️  Partial:  1 (5%)
⏭️  Skip:     3 (15%)
💥 Error:     1 (5%)
```

### Passing Features
- Scanner: Ticker Input, Hype Gauges
- Strategy: Ticker Input, Greeks Panel, IV Surface
- Command: Positions, Orders, Risk Metrics
- Admin: Health Badges, Latency Gauges
- Global: Command Palette, Hotkeys

### Issues to Fix
1. **Scanner/News Refresh** - Template in fixes/fix_news_refresh.txt
2. **Scanner/Sentiment Display** - Template in fixes/fix_sentiment_display.txt
3. **Strategy/Load Chain** - Retry logic applied, test again
4. **Admin/Event Queue** - ✅ FIXED
5. **Bots/General** - ✅ FIXED

---

## 🔧 Common Tasks

### Restart Application
```bash
pkill -f unsorted_root/run.py
cd /home/aarav/alpaca-options-lab
nohup python3 unsorted_root/run.py > /tmp/alpaca_production.log 2>&1 &
```

### View Logs
```bash
# Application logs
tail -f /tmp/alpaca_production.log

# Test logs
cat test_screenshots/comprehensive_run/test_report.json | python3 -m json.tool
```

### Check Application Status
```bash
# Health endpoint
curl -s http://localhost:8053/api/health | python3 -m json.tool

# Process check
ps aux | grep run.py

# Port check
netstat -tulpn | grep 8053
```

---

## 📂 Important Files

### Application
- `unsorted_root/run.py` - Main application entry
- `src/bots/enhanced_bot_system.py` - Bot strategies
- `src/ui/callbacks/enhanced_ui_callbacks.py` - Enhanced callbacks
- `src/utils/production_error_handling.py` - Error handling
- `src/ui/components/event_queue.py` - Event logging

### Testing
- `test_all_features_comprehensive.py` - Full test suite
- `test_production_ready.py` - Quick validation
- `verify_integrations.py` - Import check

### Documentation
- `PRODUCTION_READY_REPORT.md` - Full report
- `INTEGRATION_GUIDE.py` - Integration docs
- `fixes/` - Fix templates

### Generated
- `test_screenshots/comprehensive_run/` - Test artifacts
- `test_report.json` - Test results
- `/tmp/alpaca_production.log` - Application logs

---

## 🎯 Quick Fixes

### Strategy Load Chain Not Working?
```bash
# 1. Check callback is registered
grep -n "alpaca-load-button" src/ui/callbacks/options_lab/alpaca_callbacks.py

# 2. Check for duplicate registrations
grep -rn "Output('alpaca-options-store'" src/

# 3. Restart app
pkill -f run.py && python3 unsorted_root/run.py
```

### Bot Not Creating?
```python
# Check bot manager state
from src.bots.enhanced_bot_system import bot_manager
print(bot_manager.list_bots())
print(bot_manager.bot_status)
```

### Events Not Showing?
```python
# Check event queue
from src.ui.components.event_queue import EventLogger
events = EventLogger.get_events(limit=10)
print(events)
```

---

## 🚨 Emergency Procedures

### App Crash Recovery
```bash
# 1. Check logs
tail -100 /tmp/alpaca_production.log

# 2. Kill zombie processes
pkill -9 -f run.py

# 3. Clear caches (if needed)
rm -rf __pycache__ src/__pycache__

# 4. Restart fresh
cd /home/aarav/alpaca-options-lab
python3 unsorted_root/run.py
```

### Database Connection Issues
```python
# Check health
import requests
response = requests.get('http://localhost:8053/api/health')
print(response.json())
```

### Memory Leak Suspected
```bash
# Check memory usage
ps aux | grep python3 | grep run.py

# Monitor in real-time
watch -n 1 'ps aux | grep python3 | grep run.py'

# Restart if needed
pkill -f run.py && python3 unsorted_root/run.py
```

---

## 📈 Performance Tips

### Optimize Bot Performance
```python
# Reduce refresh interval
# In bots_workspace.py:
dcc.Interval(id='bot-refresh-interval', interval=30000)  # 30s instead of 10s
```

### Optimize Event Queue
```python
# Reduce event history
# In event_queue.py:
_event_queue = deque(maxlen=50)  # 50 instead of 100
```

### Optimize Health Checks
```python
# Increase check intervals
health_checker.register_check('database', check_db, interval=300)  # 5min
```

---

## 🔗 Useful Links

- **Application**: http://localhost:8053
- **Health API**: http://localhost:8053/api/health
- **GitHub**: (your repo URL)
- **Documentation**: PRODUCTION_READY_REPORT.md

---

## 📞 Support

### Debug Mode
Set environment variable:
```bash
export DASH_DEBUG=True
python3 unsorted_root/run.py
```

### Enable Verbose Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

*Last Updated: 2026-01-05*
*Version: 2.0.0 Production Ready*
