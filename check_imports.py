
try:
    from src.ui.layouts.bots_workspace import create_bots_workspace
    print("✅ src.ui.layouts.bots_workspace imported successfully")
except ImportError as e:
    print(f"❌ Failed to import src.ui.layouts.bots_workspace: {e}")

try:
    from src.ui.callbacks.options_lab.alpaca_callbacks_enhanced import register_enhanced_callbacks
    print("✅ src.ui.callbacks.options_lab.alpaca_callbacks_enhanced imported successfully")
except ImportError as e:
    print(f"❌ Failed to import src.ui.callbacks.options_lab.alpaca_callbacks_enhanced: {e}")
