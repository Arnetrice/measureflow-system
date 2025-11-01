# FastAPI Deprecation Warning Fix

## Issue
```
DeprecationWarning: on_event is deprecated, use lifespan event handlers instead.
```

## What Was Changed

### Before (Deprecated):
```python
@app.on_event("startup")
def start_scheduler():
    """Start the scheduler when FastAPI starts"""
    # ... startup code ...

@app.on_event("shutdown")
def shutdown_scheduler():
    """Shutdown the scheduler when FastAPI stops"""
    # ... shutdown code ...

app = FastAPI()
```

### After (Modern Approach):
```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    Replaces deprecated @app.on_event decorators
    """
    # Startup code here
    print("\n*** PDF cleanup scheduler DISABLED for Railway testing\n")

    yield  # Application runs here

    # Shutdown code here
    if scheduler:
        scheduler.shutdown(wait=False)

app = FastAPI(lifespan=lifespan)
```

## Changes Made

1. **Added import**: `from contextlib import asynccontextmanager`

2. **Created lifespan function**:
   - Replaced `@app.on_event("startup")` and `@app.on_event("shutdown")`
   - Uses modern `@asynccontextmanager` decorator
   - Code before `yield` runs on startup
   - Code after `yield` runs on shutdown

3. **Updated FastAPI initialization**:
   - Changed from `app = FastAPI()`
   - To `app = FastAPI(lifespan=lifespan)`

## Benefits

- ✅ **No deprecation warnings** - Uses modern FastAPI patterns
- ✅ **Better resource management** - Context manager ensures cleanup
- ✅ **Future-proof** - Compatible with FastAPI 0.93.0+
- ✅ **Cleaner code** - Single function handles both startup and shutdown
- ✅ **Async-ready** - Supports async startup/shutdown operations

## Verification

Server starts successfully with no warnings:
```bash
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

## Notes

- The PDF cleanup scheduler is currently disabled for testing
- To enable it, uncomment the code in the `lifespan` function (lines 81-99)
- The lifespan pattern is the recommended approach for all FastAPI applications

## References

- [FastAPI Lifespan Events Documentation](https://fastapi.tiangolo.com/advanced/events/)
- [FastAPI 0.93.0 Release Notes](https://github.com/tiangolo/fastapi/releases/tag/0.93.0)
