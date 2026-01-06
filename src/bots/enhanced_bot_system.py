"""
Enhanced Bot System with ML Strategies
=======================================
Implements advanced trading bots with machine learning, sentiment analysis,
and sophisticated options strategies.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class BotStrategy:
    """Base class for bot strategies"""
    
    def __init__(self, name: str, params: Dict):
        self.name = name
        self.params = params
        self.bot_id = params.get('bot_id', f"{name}_{datetime.now().strftime('%H%M%S')}")
        self.ticker = params.get('ticker', 'SPY')
        self.positions = []
        self.performance = {
            'pnl': 0.0,
            'win_rate': 0.0,
            'trades': 0,
            'wins': 0,
            'losses': 0
        }
    
    def analyze(self, market_data: Dict) -> Dict:
        """Analyze market and return signals"""
        raise NotImplementedError
    
    def execute(self, signals: Dict) -> List[Dict]:
        """Execute trades based on signals"""
        raise NotImplementedError
    
    def get_status(self) -> Dict:
        """Get bot status summary"""
        return {
            'bot_id': self.bot_id,
            'name': self.name,
            'ticker': self.ticker,
            'positions': len(self.positions),
            'performance': self.performance
        }


class IronCondorBot(BotStrategy):
    """Automated Iron Condor strategy bot"""
    
    def __init__(self, params: Dict):
        super().__init__("Iron Condor Bot", params)
        self.delta_target = params.get('delta_target', 0.16)
        self.dte_min = params.get('dte_min', 30)
        self.dte_max = params.get('dte_max', 45)
        self.profit_target = params.get('profit_target', 0.50)  # 50% of credit
        self.stop_loss = params.get('stop_loss', 2.0)  # 200% of credit
    
    def analyze(self, market_data: Dict) -> Dict:
        """Analyze for Iron Condor opportunities"""
        try:
            ticker = market_data.get('ticker', 'SPY')
            spot_price = market_data.get('spot_price', 0)
            chains = market_data.get('chains', {})
            iv_rank = market_data.get('iv_rank', 50)
            
            # Iron Condor works best in high IV
            if iv_rank < 40:
                return {
                    'signal': 'NO_TRADE',
                    'reason': f'IV Rank too low: {iv_rank}'
                }
            
            # Find appropriate expiration
            expirations = sorted(chains.keys())
            target_exp = None
            
            for exp in expirations:
                try:
                    exp_date = datetime.strptime(exp, '%Y-%m-%d')
                    dte = (exp_date - datetime.now()).days
                    
                    if self.dte_min <= dte <= self.dte_max:
                        target_exp = exp
                        break
                except:
                    continue
            
            if not target_exp:
                return {
                    'signal': 'NO_TRADE',
                    'reason': 'No suitable expiration found'
                }
            
            chain = chains[target_exp]
            calls = chain.get('calls', [])
            puts = chain.get('puts', [])
            
            # Find strikes for Iron Condor
            # Sell Call: ~16 delta above spot
            # Buy Call: Further OTM
            # Sell Put: ~16 delta below spot  
            # Buy Put: Further OTM
            
            sell_call = self._find_delta_strike(calls, self.delta_target, spot_price, 'call')
            buy_call = self._find_strike_above(calls, sell_call['strike'], 5) if sell_call else None
            
            sell_put = self._find_delta_strike(puts, self.delta_target, spot_price, 'put')
            buy_put = self._find_strike_below(puts, sell_put['strike'], 5) if sell_put else None
            
            if not all([sell_call, buy_call, sell_put, buy_put]):
                return {
                    'signal': 'NO_TRADE',
                    'reason': 'Could not find all four legs'
                }
            
            # Calculate net credit
            credit = (
                sell_call['bid'] + sell_put['bid'] - 
                buy_call['ask'] - buy_put['ask']
            )
            
            if credit <= 0:
                return {
                    'signal': 'NO_TRADE',
                    'reason': f'Invalid credit: ${credit:.2f}'
                }
            
            return {
                'signal': 'ENTER_IRON_CONDOR',
                'ticker': ticker,
                'expiration': target_exp,
                'legs': {
                    'sell_call': sell_call,
                    'buy_call': buy_call,
                    'sell_put': sell_put,
                    'buy_put': buy_put
                },
                'credit': credit,
                'max_profit': credit * 100,  # Per contract
                'max_loss': (buy_call['strike'] - sell_call['strike'] - credit) * 100,
                'pop': self._calculate_pop(sell_call, sell_put, spot_price)
            }
            
        except Exception as e:
            logger.error(f"Iron Condor analysis error: {e}")
            return {'signal': 'ERROR', 'error': str(e)}
    
    def _find_delta_strike(self, options: List[Dict], target_delta: float, 
                          spot: float, option_type: str) -> Optional[Dict]:
        """Find option closest to target delta"""
        best_option = None
        best_diff = float('inf')
        
        for opt in options:
            delta = abs(opt.get('delta', 0))
            
            # For calls, delta is positive; for puts, negative
            if option_type == 'call' and opt['strike'] < spot:
                continue  # OTM calls only
            if option_type == 'put' and opt['strike'] > spot:
                continue  # OTM puts only
            
            diff = abs(delta - target_delta)
            if diff < best_diff:
                best_diff = diff
                best_option = opt
        
        return best_option
    
    def _find_strike_above(self, options: List[Dict], strike: float, 
                          width: float) -> Optional[Dict]:
        """Find strike above given strike"""
        target = strike + width
        return min(
            (opt for opt in options if opt['strike'] >= target),
            key=lambda x: abs(x['strike'] - target),
            default=None
        )
    
    def _find_strike_below(self, options: List[Dict], strike: float,
                          width: float) -> Optional[Dict]:
        """Find strike below given strike"""
        target = strike - width
        return min(
            (opt for opt in options if opt['strike'] <= target),
            key=lambda x: abs(x['strike'] - target),
            default=None
        )
    
    def _calculate_pop(self, sell_call: Dict, sell_put: Dict, spot: float) -> float:
        """Calculate probability of profit"""
        # Simplified POP based on deltas
        call_delta = abs(sell_call.get('delta', 0.16))
        put_delta = abs(sell_put.get('delta', 0.16))
        
        # POP ≈ 1 - (call_delta + put_delta)
        pop = 1.0 - (call_delta + put_delta)
        return round(pop * 100, 2)
    
    def execute(self, signals: Dict) -> List[Dict]:
        """Execute Iron Condor trade"""
        if signals.get('signal') != 'ENTER_IRON_CONDOR':
            return []
        
        legs = signals['legs']
        orders = []
        
        # Sell Call
        orders.append({
            'action': 'SELL_TO_OPEN',
            'symbol': legs['sell_call']['contractSymbol'],
            'quantity': 1,
            'order_type': 'LIMIT',
            'limit_price': legs['sell_call']['bid']
        })
        
        # Buy Call
        orders.append({
            'action': 'BUY_TO_OPEN',
            'symbol': legs['buy_call']['contractSymbol'],
            'quantity': 1,
            'order_type': 'LIMIT',
            'limit_price': legs['buy_call']['ask']
        })
        
        # Sell Put
        orders.append({
            'action': 'SELL_TO_OPEN',
            'symbol': legs['sell_put']['contractSymbol'],
            'quantity': 1,
            'order_type': 'LIMIT',
            'limit_price': legs['sell_put']['bid']
        })
        
        # Buy Put
        orders.append({
            'action': 'BUY_TO_OPEN',
            'symbol': legs['buy_put']['contractSymbol'],
            'quantity': 1,
            'order_type': 'LIMIT',
            'limit_price': legs['buy_put']['ask']
        })
        
        logger.info(f"Iron Condor orders generated: {len(orders)} legs")
        return orders


class MLMomentumBot(BotStrategy):
    """ML-powered momentum trading bot"""
    
    def __init__(self, params: Dict):
        super().__init__("ML Momentum Bot", params)
        self.lookback = params.get('lookback', 20)
        self.confidence_threshold = params.get('confidence_threshold', 0.75)
        self.model = self._init_model()
    
    def _init_model(self):
        """Initialize ML model"""
        # Placeholder for actual ML model
        # In production, load trained model from file
        return None
    
    def analyze(self, market_data: Dict) -> Dict:
        """Analyze momentum with ML"""
        try:
            ticker = market_data.get('ticker', 'SPY')
            price_history = market_data.get('price_history', [])
            
            if len(price_history) < self.lookback:
                return {
                    'signal': 'NO_TRADE',
                    'reason': 'Insufficient price history'
                }
            
            # Calculate features
            prices = np.array([p['close'] for p in price_history[-self.lookback:]])
            returns = np.diff(prices) / prices[:-1]
            
            # Technical indicators
            sma_20 = np.mean(prices)
            sma_50 = np.mean([p['close'] for p in price_history[-50:]]) if len(price_history) >= 50 else sma_20
            rsi = self._calculate_rsi(prices)
            momentum = (prices[-1] - prices[0]) / prices[0]
            
            # Volatility
            volatility = np.std(returns)
            
            # Simplified ML prediction (replace with real model)
            features = np.array([
                prices[-1] / sma_20,  # Price relative to SMA
                prices[-1] / sma_50,
                rsi / 100,
                momentum,
                volatility
            ])
            
            # Mock prediction
            confidence = self._predict_direction(features)
            
            if confidence > self.confidence_threshold:
                return {
                    'signal': 'BUY_CALL',
                    'ticker': ticker,
                    'confidence': confidence,
                    'features': {
                        'rsi': rsi,
                        'momentum': momentum,
                        'sma_20': sma_20,
                        'sma_50': sma_50
                    }
                }
            elif confidence < (1 - self.confidence_threshold):
                return {
                    'signal': 'BUY_PUT',
                    'ticker': ticker,
                    'confidence': 1 - confidence,
                    'features': {
                        'rsi': rsi,
                        'momentum': momentum,
                        'sma_20': sma_20,
                        'sma_50': sma_50
                    }
                }
            else:
                return {
                    'signal': 'NO_TRADE',
                    'reason': f'Low confidence: {confidence:.2f}'
                }
                
        except Exception as e:
            logger.error(f"ML Momentum analysis error: {e}")
            return {'signal': 'ERROR', 'error': str(e)}
    
    def _calculate_rsi(self, prices: np.ndarray, period: int = 14) -> float:
        """Calculate RSI"""
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[-period:]) if len(gains) >= period else np.mean(gains)
        avg_loss = np.mean(losses[-period:]) if len(losses) >= period else np.mean(losses)
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _predict_direction(self, features: np.ndarray) -> float:
        """Predict market direction (mock)"""
        # In production, use trained ML model
        # For now, use simple heuristic
        
        # Bullish if: price > SMA, RSI < 70, positive momentum
        score = 0.5  # Neutral
        
        if features[0] > 1.0:  # Price above SMA20
            score += 0.15
        if features[1] > 1.0:  # Price above SMA50
            score += 0.10
        if features[2] < 0.7:  # RSI not overbought
            score += 0.15
        if features[3] > 0:  # Positive momentum
            score += 0.10
        
        return np.clip(score, 0, 1)
    
    def execute(self, signals: Dict) -> List[Dict]:
        """Execute momentum trade"""
        signal_type = signals.get('signal')
        
        if signal_type == 'BUY_CALL':
            return [{
                'action': 'BUY_TO_OPEN',
                'option_type': 'CALL',
                'ticker': signals['ticker'],
                'quantity': 1,
                'delta_target': 0.50,  # ATM
                'confidence': signals['confidence']
            }]
        elif signal_type == 'BUY_PUT':
            return [{
                'action': 'BUY_TO_OPEN',
                'option_type': 'PUT',
                'ticker': signals['ticker'],
                'quantity': 1,
                'delta_target': 0.50,  # ATM
                'confidence': signals['confidence']
            }]
        
        return []


class VolatilityArbitrageBot(BotStrategy):
    """Volatility arbitrage bot - trades IV skew"""
    
    def __init__(self, params: Dict):
        super().__init__("Volatility Arbitrage Bot", params)
        self.iv_threshold = params.get('iv_threshold', 0.15)  # 15% IV difference
    
    def analyze(self, market_data: Dict) -> Dict:
        """Analyze IV skew for arbitrage"""
        try:
            ticker = market_data.get('ticker')
            chains = market_data.get('chains', {})
            
            if not chains:
                return {'signal': 'NO_TRADE', 'reason': 'No chain data'}
            
            # Get first expiration
            exp = sorted(chains.keys())[0]
            chain = chains[exp]
            
            calls = chain.get('calls', [])
            puts = chain.get('puts', [])
            
            if not calls or not puts:
                return {'signal': 'NO_TRADE', 'reason': 'Incomplete chain'}
            
            # Find ATM options
            spot = market_data.get('spot_price')
            atm_call = min(calls, key=lambda x: abs(x['strike'] - spot))
            atm_put = min(puts, key=lambda x: abs(x['strike'] - spot))
            
            call_iv = atm_call.get('impliedVolatility', 0)
            put_iv = atm_put.get('impliedVolatility', 0)
            
            iv_skew = abs(call_iv - put_iv)
            
            if iv_skew > self.iv_threshold:
                # Sell expensive, buy cheap
                if call_iv > put_iv:
                    return {
                        'signal': 'SELL_CALL_BUY_PUT',
                        'ticker': ticker,
                        'expiration': exp,
                        'call': atm_call,
                        'put': atm_put,
                        'iv_skew': iv_skew,
                        'edge': (call_iv - put_iv) * 100
                    }
                else:
                    return {
                        'signal': 'SELL_PUT_BUY_CALL',
                        'ticker': ticker,
                        'expiration': exp,
                        'call': atm_call,
                        'put': atm_put,
                        'iv_skew': iv_skew,
                        'edge': (put_iv - call_iv) * 100
                    }
            
            return {
                'signal': 'NO_TRADE',
                'reason': f'IV skew too low: {iv_skew:.4f}'
            }
            
        except Exception as e:
            logger.error(f"Volatility arbitrage error: {e}")
            return {'signal': 'ERROR', 'error': str(e)}
    
    def execute(self, signals: Dict) -> List[Dict]:
        """Execute vol arbitrage trade"""
        signal_type = signals.get('signal')
        orders = []
        
        if signal_type == 'SELL_CALL_BUY_PUT':
            orders.append({
                'action': 'SELL_TO_OPEN',
                'symbol': signals['call']['contractSymbol'],
                'quantity': 1,
                'order_type': 'LIMIT',
                'limit_price': signals['call']['bid']
            })
            orders.append({
                'action': 'BUY_TO_OPEN',
                'symbol': signals['put']['contractSymbol'],
                'quantity': 1,
                'order_type': 'LIMIT',
                'limit_price': signals['put']['ask']
            })
        elif signal_type == 'SELL_PUT_BUY_CALL':
            orders.append({
                'action': 'SELL_TO_OPEN',
                'symbol': signals['put']['contractSymbol'],
                'quantity': 1,
                'order_type': 'LIMIT',
                'limit_price': signals['put']['bid']
            })
            orders.append({
                'action': 'BUY_TO_OPEN',
                'symbol': signals['call']['contractSymbol'],
                'quantity': 1,
                'order_type': 'LIMIT',
                'limit_price': signals['call']['ask']
            })
        
        return orders


class WheelStrategyBot(BotStrategy):
    """
    The Wheel Strategy Bot - Automated CSP → Covered Call rotation
    
    Phase 1: Sell Cash-Secured Puts on stocks you want to own
    Phase 2: If assigned, sell Covered Calls on the shares
    Phase 3: Repeat
    
    Best for: Neutral to bullish outlook on quality stocks
    """
    
    def __init__(self, params: Dict):
        super().__init__("Wheel Strategy Bot", params)
        self.delta_target = params.get('delta_target', 0.30)  # ~30 delta puts
        self.dte_min = params.get('dte_min', 21)
        self.dte_max = params.get('dte_max', 45)
        self.min_premium_pct = params.get('min_premium_pct', 0.015)  # 1.5% monthly
        self.current_phase = 'SELLING_PUTS'  # SELLING_PUTS or SELLING_CALLS
        self.shares_owned = 0
        self.cost_basis = 0.0
        
    def analyze(self, market_data: Dict) -> Dict:
        """Analyze for Wheel Strategy opportunities"""
        try:
            ticker = market_data.get('ticker', 'SPY')
            spot_price = market_data.get('spot_price', 0)
            chains = market_data.get('chains', {})
            iv_rank = market_data.get('iv_rank', 50)
            
            # Wheel works better in elevated IV
            if iv_rank < 25:
                return {
                    'signal': 'NO_TRADE',
                    'reason': f'IV Rank too low for premium: {iv_rank}'
                }
            
            # Find appropriate expiration
            target_exp = self._find_expiration(chains)
            if not target_exp:
                return {
                    'signal': 'NO_TRADE',
                    'reason': 'No suitable expiration found'
                }
            
            chain = chains[target_exp]
            
            if self.current_phase == 'SELLING_PUTS':
                return self._analyze_csp(ticker, spot_price, chain, target_exp)
            else:  # SELLING_CALLS
                return self._analyze_covered_call(ticker, spot_price, chain, target_exp)
                
        except Exception as e:
            logger.error(f"Wheel strategy analysis error: {e}")
            return {'signal': 'ERROR', 'error': str(e)}
    
    def _find_expiration(self, chains: Dict) -> Optional[str]:
        """Find appropriate expiration for wheel"""
        for exp in sorted(chains.keys()):
            try:
                exp_date = datetime.strptime(exp, '%Y-%m-%d')
                dte = (exp_date - datetime.now()).days
                if self.dte_min <= dte <= self.dte_max:
                    return exp
            except:
                continue
        return None
    
    def _analyze_csp(self, ticker: str, spot: float, chain: Dict, 
                     expiration: str) -> Dict:
        """Analyze Cash-Secured Put opportunity"""
        puts = chain.get('puts', [])
        if not puts:
            return {'signal': 'NO_TRADE', 'reason': 'No puts available'}
        
        # Find put with target delta
        best_put = self._find_delta_strike(puts, self.delta_target, spot, 'put')
        if not best_put:
            return {'signal': 'NO_TRADE', 'reason': 'No suitable put found'}
        
        strike = best_put['strike']
        premium = best_put.get('bid', 0)
        dte = (datetime.strptime(expiration, '%Y-%m-%d') - datetime.now()).days
        
        # Calculate annualized return
        premium_pct = premium / strike
        annualized_return = (premium_pct / dte) * 365 * 100
        
        # Check if premium is worth it
        if premium_pct < self.min_premium_pct:
            return {
                'signal': 'NO_TRADE',
                'reason': f'Premium too low: {premium_pct:.2%}'
            }
        
        # Cash required for CSP
        cash_required = strike * 100
        
        return {
            'signal': 'SELL_CSP',
            'ticker': ticker,
            'expiration': expiration,
            'put': best_put,
            'strike': strike,
            'premium': premium,
            'premium_pct': premium_pct,
            'annualized_return': annualized_return,
            'cash_required': cash_required,
            'max_profit': premium * 100,
            'max_loss': (strike - premium) * 100,
            'breakeven': strike - premium,
            'pop': (1 - abs(best_put.get('delta', 0.30))) * 100
        }
    
    def _analyze_covered_call(self, ticker: str, spot: float, chain: Dict,
                              expiration: str) -> Dict:
        """Analyze Covered Call opportunity"""
        calls = chain.get('calls', [])
        if not calls:
            return {'signal': 'NO_TRADE', 'reason': 'No calls available'}
        
        # Find call with target delta (slightly OTM)
        best_call = self._find_delta_strike(calls, self.delta_target, spot, 'call')
        if not best_call:
            return {'signal': 'NO_TRADE', 'reason': 'No suitable call found'}
        
        strike = best_call['strike']
        premium = best_call.get('bid', 0)
        dte = (datetime.strptime(expiration, '%Y-%m-%d') - datetime.now()).days
        
        # Calculate annualized return
        premium_pct = premium / spot
        annualized_return = (premium_pct / dte) * 365 * 100
        
        # Check if premium is worth it
        if premium_pct < self.min_premium_pct:
            return {
                'signal': 'NO_TRADE',
                'reason': f'Premium too low: {premium_pct:.2%}'
            }
        
        return {
            'signal': 'SELL_COVERED_CALL',
            'ticker': ticker,
            'expiration': expiration,
            'call': best_call,
            'strike': strike,
            'premium': premium,
            'premium_pct': premium_pct,
            'annualized_return': annualized_return,
            'shares_required': 100,
            'max_profit': (strike - self.cost_basis + premium) * 100 if self.cost_basis else premium * 100,
            'breakeven': self.cost_basis - premium if self.cost_basis else spot - premium,
            'pop': (1 - abs(best_call.get('delta', 0.30))) * 100
        }
    
    def execute(self, signals: Dict) -> List[Dict]:
        """Execute Wheel Strategy trade"""
        signal_type = signals.get('signal')
        orders = []
        
        if signal_type == 'SELL_CSP':
            orders.append({
                'action': 'SELL_TO_OPEN',
                'symbol': signals['put']['contractSymbol'],
                'quantity': 1,
                'order_type': 'LIMIT',
                'limit_price': signals['put']['bid'],
                'strategy': 'WHEEL_CSP',
                'notes': f"Wheel Phase 1: CSP at ${signals['strike']:.2f}, " +
                        f"Premium: ${signals['premium']:.2f}, " +
                        f"Ann. Return: {signals['annualized_return']:.1f}%"
            })
            
        elif signal_type == 'SELL_COVERED_CALL':
            orders.append({
                'action': 'SELL_TO_OPEN',
                'symbol': signals['call']['contractSymbol'],
                'quantity': 1,
                'order_type': 'LIMIT',
                'limit_price': signals['call']['bid'],
                'strategy': 'WHEEL_CC',
                'notes': f"Wheel Phase 2: CC at ${signals['strike']:.2f}, " +
                        f"Premium: ${signals['premium']:.2f}, " +
                        f"Ann. Return: {signals['annualized_return']:.1f}%"
            })
        
        return orders
    
    def handle_assignment(self, assignment_type: str, strike: float):
        """Handle option assignment"""
        if assignment_type == 'PUT_ASSIGNED':
            # We bought shares at the strike price
            self.shares_owned = 100
            self.cost_basis = strike
            self.current_phase = 'SELLING_CALLS'
            logger.info(f"PUT assigned: Bought 100 shares at ${strike:.2f}")
            
        elif assignment_type == 'CALL_ASSIGNED':
            # Shares were called away
            self.shares_owned = 0
            self.cost_basis = 0.0
            self.current_phase = 'SELLING_PUTS'
            logger.info(f"CALL assigned: Sold 100 shares at ${strike:.2f}")


class RiskManager:
    """Risk management for bot trading"""
    
    def __init__(self, account_value: float, max_risk_per_trade: float = 0.02,
                 max_portfolio_risk: float = 0.10):
        """
        Initialize risk manager.
        
        Args:
            account_value: Total account value
            max_risk_per_trade: Max risk per trade as fraction (default 2%)
            max_portfolio_risk: Max total portfolio risk (default 10%)
        """
        self.account_value = account_value
        self.max_risk_per_trade = max_risk_per_trade
        self.max_portfolio_risk = max_portfolio_risk
        self.current_risk = 0.0
        self.positions = []
    
    def calculate_position_size(self, max_loss_per_contract: float, 
                               confidence: float = 0.5) -> int:
        """
        Calculate optimal position size using modified Kelly criterion.
        
        Args:
            max_loss_per_contract: Maximum loss per contract
            confidence: Trade confidence (0-1)
            
        Returns:
            Number of contracts to trade
        """
        # Max capital at risk for this trade
        max_capital_at_risk = self.account_value * self.max_risk_per_trade
        
        # Adjust for confidence (half-Kelly)
        kelly_fraction = confidence * 0.5
        adjusted_risk = max_capital_at_risk * kelly_fraction
        
        # Calculate contracts
        if max_loss_per_contract <= 0:
            return 0
        
        contracts = int(adjusted_risk / max_loss_per_contract)
        
        # Ensure at least 1 contract if we have enough capital
        if contracts == 0 and adjusted_risk >= max_loss_per_contract:
            contracts = 1
        
        return max(0, contracts)
    
    def check_trade_allowed(self, max_loss: float) -> Tuple[bool, str]:
        """
        Check if trade is allowed under risk limits.
        
        Returns:
            (allowed: bool, reason: str)
        """
        trade_risk = max_loss / self.account_value
        
        # Check per-trade limit
        if trade_risk > self.max_risk_per_trade:
            return False, f"Trade risk {trade_risk:.1%} exceeds limit {self.max_risk_per_trade:.1%}"
        
        # Check portfolio limit
        new_total_risk = self.current_risk + trade_risk
        if new_total_risk > self.max_portfolio_risk:
            return False, f"Portfolio risk {new_total_risk:.1%} would exceed limit {self.max_portfolio_risk:.1%}"
        
        return True, "Trade allowed"
    
    def add_position(self, position_id: str, max_loss: float):
        """Record a new position"""
        self.positions.append({
            'id': position_id,
            'max_loss': max_loss,
            'risk': max_loss / self.account_value
        })
        self.current_risk += max_loss / self.account_value
    
    def remove_position(self, position_id: str):
        """Remove a closed position"""
        for i, pos in enumerate(self.positions):
            if pos['id'] == position_id:
                self.current_risk -= pos['risk']
                self.positions.pop(i)
                break
    
    def get_risk_summary(self) -> Dict:
        """Get current risk summary"""
        return {
            'account_value': self.account_value,
            'current_risk_pct': self.current_risk * 100,
            'remaining_risk_pct': (self.max_portfolio_risk - self.current_risk) * 100,
            'positions_count': len(self.positions),
            'max_per_trade_pct': self.max_risk_per_trade * 100,
            'max_portfolio_pct': self.max_portfolio_risk * 100
        }


class BotManager:
    """Manages multiple trading bots with integrated risk management"""
    
    def __init__(self, account_value: float = 100000.0):
        self.bots: Dict[str, BotStrategy] = {}
        self.active_bots = []
        self.risk_manager = RiskManager(account_value)
    
    def create_bot(self, bot_type: str, params: Dict) -> str:
        """Create a new bot instance"""
        bot_id = f"{bot_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        if bot_type == 'iron_condor':
            bot = IronCondorBot(params)
        elif bot_type == 'ml_momentum':
            bot = MLMomentumBot(params)
        elif bot_type == 'vol_arbitrage':
            bot = VolatilityArbitrageBot(params)
        elif bot_type == 'wheel':
            bot = WheelStrategyBot(params)
        else:
            raise ValueError(f"Unknown bot type: {bot_type}")
        
        self.bots[bot_id] = bot
        self.active_bots.append(bot_id)
        
        logger.info(f"Created bot: {bot_id}")
        return bot_id
    
    def run_bot(self, bot_id: str, market_data: Dict) -> Dict:
        """Run bot analysis and get signals"""
        if bot_id not in self.bots:
            return {'error': 'Bot not found'}
        
        bot = self.bots[bot_id]
        signals = bot.analyze(market_data)
        
        # Add risk check
        if signals.get('signal') not in ['NO_TRADE', 'ERROR']:
            max_loss = signals.get('max_loss', 0)
            allowed, reason = self.risk_manager.check_trade_allowed(max_loss)
            signals['risk_check'] = {
                'allowed': allowed,
                'reason': reason,
                'risk_summary': self.risk_manager.get_risk_summary()
            }
        
        return {
            'bot_id': bot_id,
            'bot_name': bot.name,
            'signals': signals,
            'performance': bot.performance
        }
    
    def execute_bot_trades(self, bot_id: str, signals: Dict) -> List[Dict]:
        """Execute trades for bot with risk management"""
        if bot_id not in self.bots:
            return []
        
        # Check risk limits
        risk_check = signals.get('risk_check', {})
        if risk_check.get('allowed') == False:
            logger.warning(f"Trade blocked by risk manager: {risk_check.get('reason')}")
            return []
        
        bot = self.bots[bot_id]
        orders = bot.execute(signals)
        
        # Calculate position size based on risk
        if orders and 'max_loss' in signals:
            confidence = signals.get('pop', 50) / 100
            position_size = self.risk_manager.calculate_position_size(
                signals['max_loss'], confidence
            )
            
            # Apply position size to orders
            for order in orders:
                order['quantity'] = max(1, position_size)
                order['risk_adjusted'] = True
        
        return orders
    
    def get_bot_status(self, bot_id: str) -> Dict:
        """Get bot status"""
        if bot_id not in self.bots:
            return {'error': 'Bot not found'}
        
        bot = self.bots[bot_id]
        return {
            'id': bot_id,
            'name': bot.name,
            'ticker': bot.ticker,
            'active': bot_id in self.active_bots,
            'performance': bot.performance,
            'positions': len(bot.positions)
        }
    
    def list_bots(self) -> List[Dict]:
        """List all bots"""
        return [self.get_bot_status(bot_id) for bot_id in self.bots.keys()]
    
    def get_available_bot_types(self) -> List[Dict]:
        """Get list of available bot types"""
        return [
            {
                'type': 'iron_condor',
                'name': 'Iron Condor Bot',
                'description': 'Sells premium on both sides with defined risk',
                'best_for': 'High IV, range-bound markets',
                'risk_level': 'Medium'
            },
            {
                'type': 'ml_momentum',
                'name': 'ML Momentum Bot',
                'description': 'Uses ML to predict direction and trades calls/puts',
                'best_for': 'Trending markets',
                'risk_level': 'High'
            },
            {
                'type': 'vol_arbitrage',
                'name': 'Volatility Arbitrage Bot',
                'description': 'Trades IV skew between calls and puts',
                'best_for': 'IV mispricing',
                'risk_level': 'Medium'
            },
            {
                'type': 'wheel',
                'name': 'Wheel Strategy Bot',
                'description': 'Rotates between CSPs and covered calls',
                'best_for': 'Income generation on quality stocks',
                'risk_level': 'Low-Medium'
            }
        ]
    
    def stop_bot(self, bot_id: str) -> bool:
        """Stop a running bot"""
        if bot_id in self.active_bots:
            self.active_bots.remove(bot_id)
            logger.info(f"Bot stopped: {bot_id}")
            return True
        return False
    
    def delete_bot(self, bot_id: str) -> bool:
        """Delete a bot"""
        self.stop_bot(bot_id)
        if bot_id in self.bots:
            del self.bots[bot_id]
            logger.info(f"Bot deleted: {bot_id}")
            return True
        return False


# Global bot manager instance
bot_manager = BotManager()
