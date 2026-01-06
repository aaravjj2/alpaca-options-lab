"""Shim for `guard`/risk guard modules."""
try:
    from financial_dashboard.engines.risk.guard import get_risk_manager, RiskViolation, OrderRequest  # type: ignore
except Exception:
    try:
        from engines.risk.guard import get_risk_manager, RiskViolation, OrderRequest  # type: ignore
    except Exception:
        from dataclasses import dataclass

        @dataclass
        class OrderRequest:
            ticker: str = ''
            quantity: int = 0
            side: str = ''

        class RiskViolation(Exception):
            pass

        def get_risk_manager():
            class _RM:
                def get_risk_limits(self):
                    return {"MAX_POSITION_SIZE": 100}
                def get_portfolio_state(self):
                    return {"positions": [], "exposure": 0}
            return _RM()
