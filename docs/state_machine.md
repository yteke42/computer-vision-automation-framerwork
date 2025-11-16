# State Machine Documentation

## Workflow States

The automation framework uses a state machine to manage workflow progression.

### States

- **IDLE** - Ready state, waiting for task
- **WAITING** - Waiting for input or confirmation
- **PROCESSING** - Task is being processed
- **CONFIRMATION** - Confirmation required
- **SELECTION** - Selection screen active
- **ACTIVE** - Active processing state
- **COMPLETION** - Completion screen
- **RESET** - Reset/restart state

### State Transitions

States transition based on template matching and OCR detection results.
You can configure this states based on your automation workflow.

