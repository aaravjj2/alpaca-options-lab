"""
Event Queue System for Admin Workspace
=======================================

Provides centralized event logging and display for the admin dashboard.
"""

import logging
from collections import deque
from datetime import datetime
from dash import html, dcc
from typing import Dict, List

logger = logging.getLogger(__name__)

# Global event queue (in production, use Redis or TimescaleDB)
_event_queue = deque(maxlen=100)


class EventLogger:
    """Centralized event logger for dashboard monitoring."""
    
    SEVERITY_LEVELS = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    
    SEVERITY_COLORS = {
        'CRITICAL': '#ef4444',
        'ERROR': '#f97316',
        'WARNING': '#eab308',
        'INFO': '#3b82f6',
        'DEBUG': '#6b7280'
    }
    
    @staticmethod
    def log_event(event_type: str, message: str, severity: str = 'INFO', metadata: Dict = None):
        """
        Log an event to the queue.
        
        Args:
            event_type: Type of event (e.g., 'TRADE_EXECUTED', 'DATA_LOADED')
            message: Human-readable event message
            severity: Event severity level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            metadata: Optional additional event data
        """
        if severity not in EventLogger.SEVERITY_LEVELS:
            severity = 'INFO'
        
        event = {
            'timestamp': datetime.now().isoformat(),
            'type': event_type,
            'message': message,
            'severity': severity,
            'metadata': metadata or {}
        }
        
        _event_queue.append(event)
        
        # Also log to standard logger
        log_method = getattr(logger, severity.lower(), logger.info)
        log_method(f"[{event_type}] {message}")
    
    @staticmethod
    def get_events(limit: int = 50, severity_filter: List[str] = None) -> List[Dict]:
        """
        Retrieve events from the queue.
        
        Args:
            limit: Maximum number of events to return
            severity_filter: Optional list of severity levels to filter by
            
        Returns:
            List of event dictionaries
        """
        events = list(_event_queue)
        
        if severity_filter:
            events = [e for e in events if e['severity'] in severity_filter]
        
        # Return newest first
        return events[-limit:][::-1]
    
    @staticmethod
    def clear_events():
        """Clear all events from the queue."""
        _event_queue.clear()


def create_event_queue_component():
    """
    Create the event queue UI component for admin workspace.
    
    Returns:
        html.Div: Event queue display component
    """
    return html.Div([
        # Header with controls
        html.Div([
            html.H4("📋 Event Queue", 
                   style={'color': '#FFFFFF', 'margin': '0', 'flex': '1'}),
            html.Div([
                dcc.Dropdown(
                    id='event-severity-filter',
                    options=[
                        {'label': '🔴 Critical', 'value': 'CRITICAL'},
                        {'label': '🟠 Error', 'value': 'ERROR'},
                        {'label': '🟡 Warning', 'value': 'WARNING'},
                        {'label': '🔵 Info', 'value': 'INFO'},
                        {'label': '⚪ Debug', 'value': 'DEBUG'},
                        {'label': 'All', 'value': 'ALL'}
                    ],
                    value='ALL',
                    clearable=False,
                    style={
                        'width': '150px',
                        'marginRight': '10px'
                    }
                ),
                html.Button(
                    '🗑️ Clear',
                    id='event-queue-clear-btn',
                    n_clicks=0,
                    style={
                        'padding': '6px 12px',
                        'backgroundColor': '#ef4444',
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '4px',
                        'cursor': 'pointer'
                    }
                )
            ], style={'display': 'flex', 'alignItems': 'center'})
        ], style={
            'display': 'flex',
            'alignItems': 'center',
            'justifyContent': 'space-between',
            'marginBottom': '15px'
        }),
        
        # Event display container
        html.Div(
            id='admin-event-queue-container',
            children=[_render_no_events_placeholder()],
            style={
                'maxHeight': '400px',
                'overflowY': 'auto',
                'padding': '15px',
                'backgroundColor': '#2a2a2a',
                'borderRadius': '8px',
                'border': '1px solid #444'
            }
        ),
        
        # Auto-refresh interval
        dcc.Interval(
            id='admin-event-queue-interval',
            interval=5000,  # Update every 5 seconds
            n_intervals=0
        )
    ], style={'marginTop': '20px'})


def _render_no_events_placeholder():
    """Render placeholder when no events exist."""
    return html.Div([
        html.P("📭 No events", 
              style={
                  'color': '#6b7280',
                  'textAlign': 'center',
                  'padding': '20px',
                  'margin': '0'
              })
    ])


def render_event_queue(events: List[Dict]) -> List:
    """
    Render event queue items.
    
    Args:
        events: List of event dictionaries
        
    Returns:
        List of html components for event display
    """
    if not events:
        return [_render_no_events_placeholder()]
    
    return [
        html.Div([
            # Timestamp
            html.Div([
                html.Span(
                    _format_timestamp(event['timestamp']),
                    style={
                        'color': '#9ca3af',
                        'fontSize': '11px',
                        'fontFamily': 'monospace'
                    }
                )
            ], style={'marginBottom': '4px'}),
            
            # Event header (type + severity)
            html.Div([
                html.Span(
                    f"{_get_severity_emoji(event['severity'])} {event['type']}",
                    style={
                        'color': EventLogger.SEVERITY_COLORS.get(event['severity'], '#3b82f6'),
                        'fontWeight': 'bold',
                        'fontSize': '13px',
                        'marginRight': '10px'
                    }
                ),
                html.Span(
                    event['severity'],
                    style={
                        'color': '#FFFFFF',
                        'fontSize': '10px',
                        'padding': '2px 6px',
                        'backgroundColor': EventLogger.SEVERITY_COLORS.get(event['severity'], '#3b82f6'),
                        'borderRadius': '3px',
                        'fontWeight': 'bold'
                    }
                )
            ], style={'marginBottom': '6px'}),
            
            # Message
            html.Div([
                html.Span(
                    event['message'],
                    style={
                        'color': '#d1d5db',
                        'fontSize': '13px',
                        'lineHeight': '1.4'
                    }
                )
            ]),
            
            # Metadata (if present)
            _render_event_metadata(event.get('metadata', {}))
            
        ], style={
            'marginBottom': '12px',
            'paddingBottom': '12px',
            'borderBottom': '1px solid #374151'
        })
        for event in events
    ]


def _format_timestamp(iso_timestamp: str) -> str:
    """Format ISO timestamp for display."""
    try:
        dt = datetime.fromisoformat(iso_timestamp)
        return dt.strftime('%H:%M:%S.%f')[:-3]  # HH:MM:SS.mmm
    except:
        return iso_timestamp.split('T')[1][:12] if 'T' in iso_timestamp else iso_timestamp


def _get_severity_emoji(severity: str) -> str:
    """Get emoji for severity level."""
    emoji_map = {
        'CRITICAL': '🔴',
        'ERROR': '🟠',
        'WARNING': '🟡',
        'INFO': '🔵',
        'DEBUG': '⚪'
    }
    return emoji_map.get(severity, '🔵')


def _render_event_metadata(metadata: Dict) -> html.Div:
    """Render event metadata if present."""
    if not metadata:
        return html.Div()
    
    return html.Div([
        html.Details([
            html.Summary('📋 Metadata', 
                        style={'color': '#9ca3af', 'fontSize': '11px', 'cursor': 'pointer', 'marginTop': '6px'}),
            html.Pre(
                str(metadata),
                style={
                    'color': '#d1d5db',
                    'fontSize': '11px',
                    'backgroundColor': '#1a1a1a',
                    'padding': '8px',
                    'borderRadius': '4px',
                    'marginTop': '6px',
                    'overflowX': 'auto'
                }
            )
        ])
    ])


# Convenience function for logging common event types
def log_trade_event(action: str, ticker: str, details: str, success: bool = True):
    """Log a trading event."""
    severity = 'INFO' if success else 'ERROR'
    EventLogger.log_event(
        'TRADE_EXECUTED' if success else 'TRADE_FAILED',
        f"{action} {ticker}: {details}",
        severity,
        {'ticker': ticker, 'action': action}
    )


def log_data_event(source: str, ticker: str, success: bool = True, error: str = None):
    """Log a data loading event."""
    if success:
        EventLogger.log_event(
            'DATA_LOADED',
            f"Loaded data for {ticker} from {source}",
            'INFO',
            {'ticker': ticker, 'source': source}
        )
    else:
        EventLogger.log_event(
            'DATA_LOAD_FAILED',
            f"Failed to load {ticker} from {source}: {error}",
            'ERROR',
            {'ticker': ticker, 'source': source, 'error': error}
        )


def log_bot_event(bot_id: str, action: str, details: str):
    """Log a bot-related event."""
    EventLogger.log_event(
        'BOT_ACTION',
        f"Bot {bot_id}: {action} - {details}",
        'INFO',
        {'bot_id': bot_id, 'action': action}
    )


def log_system_event(component: str, message: str, severity: str = 'INFO'):
    """Log a system event."""
    EventLogger.log_event(
        'SYSTEM',
        f"{component}: {message}",
        severity,
        {'component': component}
    )
