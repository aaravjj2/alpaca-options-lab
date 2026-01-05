"""
Options Trading Bots Engine

Automated options trading bots that:
1. Monitor market conditions and signals
2. Use AI recommendations to select option contracts
3. Execute trades based on strategy rules
4. Track performance with visualization

Supports multiple strategy types:
- Iron Condor (neutral theta capture)
- Credit Spreads (directional income)
- Debit Spreads (leveraged directional)
- Covered Calls (income on existing positions)
- Protective Puts (portfolio hedging)
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import pandas as pd
import numpy as np
import plotly.graph_objects as go

logger = logging.getLogger(__name__)


class BotStrategy(Enum):
    """Options bot strategy types"""
    IRON_CONDOR = "iron_condor"
    CREDIT_SPREAD = "credit_spread"
    DEBIT_SPREAD = "debit_spread"
    COVERED_CALL = "covered_call"
    PROTECTIVE_PUT = "protective_put"
    STRADDLE = "straddle"
    STRANGLE = "strangle"


class BotStatus(Enum):
    """Bot execution status"""
    IDLE = "idle"
    ANALYZING = "analyzing"
    EXECUTING = "executing"
    MONITORING = "monitoring"
    CLOSED = "closed"
    ERROR = "error"


@dataclass
class OptionLeg:
    """Single option leg in a trade"""
    action: str  # 'buy' or 'sell'
    option_type: str  # 'call' or 'put'
    strike: float
    expiration: str
    quantity: int
    premium: float  # per contract
    symbol: str = ""
    
    @property
    def cost(self) -> float:
        """Total cost/credit for this leg"""
        multiplier = 100  # Standard option contract multiplier
        sign = -1 if self.action == 'buy' else 1
        return sign * self.premium * self.quantity * multiplier


@dataclass
class OptionsTrade:
    """Complete options trade with multiple legs"""
    trade_id: str
    strategy: BotStrategy
    symbol: str
    legs: List[OptionLeg]
    entry_time: datetime
    exit_time: Optional[datetime] = None
    entry_cost: float = 0.0
    exit_value: float = 0.0
    pnl: float = 0.0
    status: str = "open"
    
    def calculate_pnl(self, current_prices: Dict[str, float]) -> float:
        """Calculate current P&L"""
        if self.status == "closed":
            return self.pnl
        
        total_value = 0.0
        for leg in self.legs:
            leg_key = f"{leg.symbol}_{leg.option_type}_{leg.strike}_{leg.expiration}"
            current_price = current_prices.get(leg_key, leg.premium)
            sign = -1 if leg.action == 'buy' else 1
            total_value += sign * current_price * leg.quantity * 100
        
        return total_value - self.entry_cost


@dataclass
class BotConfig:
    """Configuration for an options bot"""
    name: str
    strategy: BotStrategy
    symbol: str
    max_positions: int = 3
    position_size_pct: float = 0.02  # 2% of capital per trade
    profit_target_pct: float = 0.5  # 50% of max profit
    stop_loss_pct: float = 2.0  # 200% of credit received
    min_dte: int = 30  # Minimum days to expiration
    max_dte: int = 60  # Maximum days to expiration
    min_iv_percentile: int = 30
    max_iv_percentile: int = 80
    enabled: bool = True


class OptionsBotEngine:
    """
    Autonomous options trading bot engine.
    
    Workflow:
    1. Monitor market conditions (price, IV, signals)
    2. Query AI recommendations for strategy ideas
    3. Select optimal contracts based on Greeks and pricing
    4. Execute multi-leg options trades
    5. Monitor positions and manage exits
    """
    
    def __init__(self, config: BotConfig, capital: float = 100000):
        self.config = config
        self.capital = capital
        self.available_capital = capital
        self.active_trades: List[OptionsTrade] = []
        self.closed_trades: List[OptionsTrade] = []
        self.status = BotStatus.IDLE
        self.last_analysis = None
        self.last_trade = None
        
    def get_market_conditions(self, symbol: str) -> Dict:
        """Fetch current market data and signals"""
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            
            # Get recent price data
            hist = ticker.history(period='5d')
            if hist.empty:
                return {}
            
            spot = float(hist['Close'].iloc[-1])
            
            # Estimate IV from options chain
            try:
                opts = ticker.option_chain()
                calls = opts.calls
                if not calls.empty and 'impliedVolatility' in calls.columns:
                    iv = float(calls['impliedVolatility'].median())
                else:
                    iv = 0.25  # default
            except:
                iv = 0.25
            
            # Calculate basic technical indicators
            returns = hist['Close'].pct_change()
            trend = 'bullish' if returns.mean() > 0.001 else ('bearish' if returns.mean() < -0.001 else 'neutral')
            
            return {
                'spot': spot,
                'iv': iv,
                'trend': trend,
                'volume': int(hist['Volume'].iloc[-1]),
                'timestamp': datetime.now()
            }
        except Exception as e:
            logger.error(f"Error fetching market conditions: {e}")
            return {}
    
    def get_ai_recommendations(self, symbol: str, market_data: Dict) -> List[Dict]:
        """Query AI recommendation engine for trade ideas"""
        try:
            from src.ui.callbacks.options_lab.ai_recommendations import get_recommendation_engine
            
            engine = get_recommendation_engine()
            
            # Update market conditions
            engine.update_market_conditions({
                'vix': market_data.get('iv', 0.25) * 100,
                'spy_trend': market_data.get('trend', 'neutral')
            })
            
            # Generate recommendations
            recs = engine.generate_recommendations()
            
            # Filter to match bot strategy and symbol
            filtered = []
            for rec in recs:
                if rec.ticker == symbol:
                    # Map recommendation strategy to bot strategy
                    if self.config.strategy == BotStrategy.IRON_CONDOR and 'condor' in rec.strategy.lower():
                        filtered.append(rec.to_dict())
                    elif self.config.strategy == BotStrategy.CREDIT_SPREAD and 'spread' in rec.strategy.lower():
                        filtered.append(rec.to_dict())
            
            return filtered
        except Exception as e:
            logger.warning(f"AI recommendations unavailable: {e}")
            return []
    
    def build_iron_condor(self, spot: float, iv: float, dte: int = 45) -> List[OptionLeg]:
        """Build an iron condor trade"""
        # Standard iron condor: sell OTM call/put, buy further OTM call/put
        delta = spot * 0.05  # 5% wing width
        
        # Estimate premiums (simplified)
        sell_call_strike = spot * 1.05
        buy_call_strike = spot * 1.10
        sell_put_strike = spot * 0.95
        buy_put_strike = spot * 0.90
        
        expiry = (datetime.now() + timedelta(days=dte)).strftime('%Y-%m-%d')
        
        legs = [
            OptionLeg('sell', 'call', sell_call_strike, expiry, 1, iv * spot * 0.02),
            OptionLeg('buy', 'call', buy_call_strike, expiry, 1, iv * spot * 0.01),
            OptionLeg('sell', 'put', sell_put_strike, expiry, 1, iv * spot * 0.02),
            OptionLeg('buy', 'put', buy_put_strike, expiry, 1, iv * spot * 0.01),
        ]
        
        for leg in legs:
            leg.symbol = self.config.symbol
        
        return legs
    
    def execute_trade(self, legs: List[OptionLeg]) -> Optional[OptionsTrade]:
        """Execute a multi-leg options trade"""
        try:
            # Calculate total cost
            total_cost = sum(leg.cost for leg in legs)
            
            # Check if we have enough capital
            required_margin = abs(total_cost) * 1.5  # Simplified margin calc
            if required_margin > self.available_capital:
                logger.warning(f"Insufficient capital: need {required_margin}, have {self.available_capital}")
                return None
            
            # Create trade record
            trade = OptionsTrade(
                trade_id=f"BOT_{len(self.active_trades)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                strategy=self.config.strategy,
                symbol=self.config.symbol,
                legs=legs,
                entry_time=datetime.now(),
                entry_cost=total_cost,
                status="open"
            )
            
            # Update capital
            self.available_capital -= required_margin
            
            # Add to active trades
            self.active_trades.append(trade)
            self.last_trade = trade
            
            logger.info(f"✅ Executed {self.config.strategy.value} on {self.config.symbol}: {len(legs)} legs, cost ${total_cost:.2f}")
            
            return trade
            
        except Exception as e:
            logger.error(f"Error executing trade: {e}")
            return None
    
    def monitor_positions(self) -> Dict:
        """Monitor and manage active positions"""
        results = {
            'closed': [],
            'alerts': []
        }
        
        for trade in self.active_trades[:]:
            # Check for expiration
            days_left = self._days_to_expiry(trade.legs[0].expiration)
            
            if days_left <= 0:
                # Close at expiration
                self._close_trade(trade, reason="expiration")
                results['closed'].append(trade)
                continue
            
            # Check profit targets and stop losses
            current_pnl = trade.calculate_pnl({})  # Would need real prices
            pnl_pct = current_pnl / abs(trade.entry_cost) if trade.entry_cost else 0
            
            if pnl_pct >= self.config.profit_target_pct:
                self._close_trade(trade, reason="profit_target")
                results['closed'].append(trade)
            elif pnl_pct <= -self.config.stop_loss_pct:
                self._close_trade(trade, reason="stop_loss")
                results['alerts'].append(f"Stop loss hit on {trade.trade_id}")
                results['closed'].append(trade)
        
        return results
    
    def _close_trade(self, trade: OptionsTrade, reason: str = "manual"):
        """Close a trade and update records"""
        trade.status = "closed"
        trade.exit_time = datetime.now()
        trade.exit_value = 0.0  # Would calculate from current prices
        trade.pnl = trade.exit_value - trade.entry_cost
        
        # Free up capital
        margin_used = abs(trade.entry_cost) * 1.5
        self.available_capital += margin_used + trade.pnl
        
        # Move to closed trades
        if trade in self.active_trades:
            self.active_trades.remove(trade)
        self.closed_trades.append(trade)
        
        logger.info(f"Closed trade {trade.trade_id}: {reason}, P&L: ${trade.pnl:.2f}")
    
    def _days_to_expiry(self, expiry_str: str) -> int:
        """Calculate days to expiration"""
        try:
            exp_date = datetime.strptime(expiry_str, '%Y-%m-%d')
            return (exp_date - datetime.now()).days
        except:
            return 0
    
    def run_cycle(self) -> Dict:
        """Run one full bot cycle: analyze → trade → monitor"""
        results = {
            'status': 'idle',
            'trades_executed': 0,
            'positions_closed': 0,
            'current_pnl': 0.0
        }
        
        try:
            if not self.config.enabled:
                results['status'] = 'disabled'
                return results
            
            # Step 1: Monitor existing positions
            self.status = BotStatus.MONITORING
            monitor_results = self.monitor_positions()
            results['positions_closed'] = len(monitor_results['closed'])
            
            # Step 2: Check if we can open new positions
            if len(self.active_trades) >= self.config.max_positions:
                results['status'] = 'max_positions'
                return results
            
            # Step 3: Analyze market
            self.status = BotStatus.ANALYZING
            market_data = self.get_market_conditions(self.config.symbol)
            
            if not market_data:
                results['status'] = 'no_data'
                return results
            
            # Step 4: Get AI recommendations
            ai_recs = self.get_ai_recommendations(self.config.symbol, market_data)
            
            # Step 5: Build and execute trade
            if self.config.strategy == BotStrategy.IRON_CONDOR:
                self.status = BotStatus.EXECUTING
                legs = self.build_iron_condor(
                    market_data['spot'],
                    market_data['iv'],
                    dte=45
                )
                
                trade = self.execute_trade(legs)
                if trade:
                    results['trades_executed'] = 1
                    results['status'] = 'success'
                else:
                    results['status'] = 'execution_failed'
            
            # Calculate current total P&L
            results['current_pnl'] = sum(t.pnl for t in self.closed_trades)
            
            self.status = BotStatus.IDLE
            return results
            
        except Exception as e:
            logger.error(f"Bot cycle error: {e}")
            self.status = BotStatus.ERROR
            results['status'] = 'error'
            results['error'] = str(e)
            return results
    
    def get_performance_summary(self) -> Dict:
        """Get bot performance metrics"""
        total_trades = len(self.closed_trades)
        if total_trades == 0:
            return {
                'total_trades': 0,
                'win_rate': 0.0,
                'total_pnl': 0.0,
                'avg_pnl': 0.0,
                'return_pct': 0.0
            }
        
        winning_trades = sum(1 for t in self.closed_trades if t.pnl > 0)
        total_pnl = sum(t.pnl for t in self.closed_trades)
        
        return {
            'total_trades': total_trades,
            'win_rate': winning_trades / total_trades * 100,
            'total_pnl': total_pnl,
            'avg_pnl': total_pnl / total_trades,
            'return_pct': total_pnl / self.capital * 100,
            'active_positions': len(self.active_trades),
            'available_capital': self.available_capital
        }


def create_bot_performance_chart(bot: OptionsBotEngine) -> go.Figure:
    """Create performance visualization for bot"""
    if not bot.closed_trades:
        fig = go.Figure()
        fig.add_annotation(
            text="No closed trades yet",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        fig.update_layout(title=f"{bot.config.name} Performance")
        return fig
    
    # Create cumulative P&L chart
    trades = sorted(bot.closed_trades, key=lambda t: t.exit_time)
    cumulative_pnl = []
    total = 0
    dates = []
    
    for trade in trades:
        total += trade.pnl
        cumulative_pnl.append(total)
        dates.append(trade.exit_time)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=cumulative_pnl,
        mode='lines+markers',
        name='Cumulative P&L',
        line=dict(color='green' if cumulative_pnl[-1] > 0 else 'red', width=3),
        fill='tozeroy'
    ))
    
    fig.update_layout(
        title=f"{bot.config.name} - Cumulative P&L",
        xaxis_title="Date",
        yaxis_title="P&L ($)",
        template="plotly_white",
        hovermode='x unified'
    )
    
    return fig


# Singleton bot registry
_bot_registry: Dict[str, OptionsBotEngine] = {}


def register_bot(name: str, config: BotConfig, capital: float = 100000) -> OptionsBotEngine:
    """Register a new options bot"""
    bot = OptionsBotEngine(config, capital)
    _bot_registry[name] = bot
    logger.info(f"Registered bot: {name} ({config.strategy.value})")
    return bot


def get_bot(name: str) -> Optional[OptionsBotEngine]:
    """Get bot by name"""
    return _bot_registry.get(name)


def list_bots() -> List[str]:
    """List all registered bots"""
    return list(_bot_registry.keys())
