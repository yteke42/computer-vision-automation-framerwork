# Unused Code Notes

This document explains code that appears unused but is intentionally kept for specific reasons.

## Intentionally Unused (Available for Future Use)

### `src/core/task_orchestrator.py` - TaskOrchestrator Class

**Status:** Not currently used in main workflow

**Reason:** This class provides a higher-level abstraction layer for task orchestration. While the current implementation uses `TaskManager` directly, `TaskOrchestrator` is available for:
- Future extensions that need more structured task coordination
- Custom implementations requiring stateful task management
- Applications that want a wrapper around TaskManager

**Usage:** Can be imported and used if needed:
```python
from src.core.task_orchestrator import TaskOrchestrator
orchestrator = TaskOrchestrator(task_manager, "worker-01")
```

## Fixed Issues

### 1. Unused Imports in `src/web/app.py`
**Fixed:** Removed duplicate and unused imports:
- Removed duplicate `DB_CONFIG`, `APP_CONFIG` imports
- Removed unused `DatabaseManager`, `TaskManager` imports
- Removed unused `json`, `datetime`, `date` imports

### 2. Worker Node Method Calls
**Fixed:** Updated all examples to properly pass `db_manager` parameter:
- `worker.register_node(db_manager)` - was missing db_manager
- `worker.unregister_node(db_manager)` - was missing db_manager  
- `worker.send_heartbeat(db_manager)` - was using `update_heartbeat()` instead

**Files Fixed:**
- `examples/worker_node_example.py`
- `examples/complete_workflow_example.py`

## Currently Used (Not Unused)

### `get_task_status()` in TaskManager
**Status:** Used in tests (`tests/test_database.py`)
**Purpose:** Provides task statistics for monitoring and testing

## Code Quality

All remaining code is either:
1. **Used** - Referenced in the codebase
2. **Tested** - Has unit tests
3. **Documented** - Available for future use with clear documentation
4. **Fixed** - Unused imports and bugs have been resolved

