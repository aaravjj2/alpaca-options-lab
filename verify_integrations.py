#!/usr/bin/env python3
"""
Verify all integrations are working
"""

import sys
import importlib

print("Verifying integrations...")
print()

checks = [
    ('Event Queue Component', 'src.ui.components.event_queue'),
    ('Bots Workspace', 'src.ui.layouts.bots_workspace'),
    ('Enhanced UI Callbacks', 'src.ui.callbacks.enhanced_ui_callbacks'),
    ('Enhanced Bot System', 'src.bots.enhanced_bot_system'),
    ('Production Error Handling', 'src.utils.production_error_handling'),
]

passed = 0
failed = 0

for name, module_path in checks:
    try:
        importlib.import_module(module_path)
        print(f"✅ {name}: OK")
        passed += 1
    except Exception as e:
        print(f"❌ {name}: FAILED - {e}")
        failed += 1

print()
print(f"Results: {passed}/{len(checks)} passed")

sys.exit(0 if failed == 0 else 1)
