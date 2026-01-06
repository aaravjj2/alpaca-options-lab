"""
Unit Tests for Bot Engine
==========================
Tests for BotEngine lifecycle, state transitions, and error handling.
"""

import pytest
import logging
from datetime import datetime


class TestBotEngineImport:
    """Test that bot engine can be imported."""
    
    def test_import_bot_engine_module(self):
        """Verify bot_engine module imports without error."""
        from financial_dashboard.services.bot_engine import (
            BotStatus,
            get_bot_manager,
        )
        assert BotStatus is not None
    
    def test_import_strategy_bot(self):
        """Verify StrategyBot class imports."""
        from financial_dashboard.services.bot_engine import StrategyBot
        assert StrategyBot is not None
    
    def test_import_broker(self):
        """Verify broker components import."""
        from financial_dashboard.services.bot_engine import (
            get_broker,
            Side,
            OrderType,
        )
        assert get_broker is not None


class TestBotManagerLifecycle:
    """Test bot registration and state transitions."""
    
    def test_get_bot_manager_singleton(self):
        """Verify bot manager returns singleton instance."""
        from financial_dashboard.services.bot_engine import get_bot_manager
        manager1 = get_bot_manager()
        manager2 = get_bot_manager()
        assert manager1 is manager2
    
    def test_register_bot(self):
        """Test registering a new bot."""
        from financial_dashboard.services.bot_engine import get_bot_manager, BotConfig
        
        manager = get_bot_manager()
        config = BotConfig(
            ticker="SPY",
            strategy_name="test_strategy",
            entry_threshold=30,
            exit_threshold=70,
            position_size=100,
            max_loss_pct=0.05,
            take_profit_pct=0.10,
        )
        
        bot = manager.create_bot("test_bot_001", config)
        assert bot is not None
        assert bot.bot_id == "test_bot_001"
    
    def test_bot_state_transitions(self):
        """Test bot can transition between states."""
        from financial_dashboard.services.bot_engine import (
            get_bot_manager,
            BotConfig,
            BotStatus,
        )
        
        manager = get_bot_manager()
        config = BotConfig(
            ticker="QQQ",
            strategy_name="state_test",
            entry_threshold=30,
            exit_threshold=70,
            position_size=50,
        )
        
        bot = manager.create_bot("state_test_bot", config)
        
        # Initial state should be IDLE or STOPPED
        assert bot.status in [BotStatus.IDLE, BotStatus.STOPPED]
        
        # Start bot (mock mode)
        bot.start()
        assert bot.status == BotStatus.RUNNING
        
        # Stop bot
        bot.stop()
        assert bot.status == BotStatus.STOPPED


class TestStrategyRegistry:
    """Test strategy discovery and registry."""
    
    def test_registry_singleton(self):
        """Verify registry is singleton."""
        from financial_dashboard.services.options_service.strategies.strategy_registry import (
            StrategyRegistry,
        )
        r1 = StrategyRegistry.get_instance()
        r2 = StrategyRegistry.get_instance()
        assert r1 is r2
    
    def test_list_strategies(self):
        """Test listing available strategies."""
        from financial_dashboard.services.options_service.strategies.strategy_registry import (
            StrategyRegistry,
        )
        registry = StrategyRegistry.get_instance()
        strategies = registry.list_strategies()
        assert isinstance(strategies, list)


class TestConfigFocusAssets:
    """Test focus assets configuration."""
    
    def test_import_focus_assets(self):
        """Verify focus_assets imports."""
        from financial_dashboard.config.focus_assets import (
            PRIMARY_WATCHLIST,
            ASSET_METADATA,
            get_primary_watchlist,
        )
        assert PRIMARY_WATCHLIST is not None
        assert len(PRIMARY_WATCHLIST) > 0
    
    def test_primary_watchlist_not_empty(self):
        """Verify PRIMARY_WATCHLIST has tickers."""
        from financial_dashboard.config.focus_assets import PRIMARY_WATCHLIST
        assert len(PRIMARY_WATCHLIST) >= 5
        assert "SPY" in PRIMARY_WATCHLIST
        assert "GLD" in PRIMARY_WATCHLIST
    
    def test_asset_metadata_has_spy(self):
        """Verify SPY has metadata."""
        from financial_dashboard.config.focus_assets import ASSET_METADATA
        assert "SPY" in ASSET_METADATA
        assert "name" in ASSET_METADATA["SPY"]
    
    def test_get_asset_info(self):
        """Test get_asset_info helper."""
        from financial_dashboard.config.focus_assets import get_asset_info
        info = get_asset_info("SPY")
        assert info["name"] == "SPDR S&P 500"


class TestRequirementsDependencies:
    """Test that key dependencies can be imported."""
    
    def test_dash_import(self):
        """Verify dash imports."""
        import dash
        assert dash.__version__ is not None
    
    def test_dash_bootstrap_import(self):
        """Verify dash_bootstrap_components imports."""
        import dash_bootstrap_components as dbc
        assert dbc is not None
    
    def test_plotly_import(self):
        """Verify plotly imports."""
        import plotly
        assert plotly.__version__ is not None
    
    def test_pandas_import(self):
        """Verify pandas imports."""
        import pandas as pd
        assert pd.__version__ is not None
    
    def test_numpy_import(self):
        """Verify numpy imports."""
        import numpy as np
        assert np.__version__ is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
