# Deployment Notes - Preventing Stale Code Issues

## Problem
The server can sometimes run stale code even after changes are made, causing features to not appear or behave incorrectly.

## Solutions

### 1. **Use `restart_server.bat` for Development**
This script:
- Stops any running server instances
- Clears Python bytecode cache (`.pyc` files and `__pycache__` folders)
- Starts the server with auto-reload enabled

**Usage:**
```bash
restart_server.bat
```

### 2. **Use `fresh_start.bat` for Complete Reset**
Use this when you suspect cache issues or after major changes:
- Kills all Python processes
- Clears all cache files
- Starts fresh

**Usage:**
```bash
fresh_start.bat
```

### 3. **Auto-Reload is Enabled**
The server runs with `reload=True`, which means:
- ✅ Automatically restarts when `.py` files change
- ✅ Watches for file modifications
- ⚠️ May not catch all import caching issues
- ⚠️ May not detect changes in deeply nested imports immediately

### 4. **When to Manually Restart**
Restart the server manually if:
- Changes don't appear after saving files
- You see unexpected behavior that should be fixed
- You've made changes to imported modules
- You've added/removed files
- After pulling from git

### 5. **Production Deployment**
For production (Railway, etc.):
- Set `reload=False` in production
- Use process managers (systemd, PM2, etc.)
- Clear cache before deployment
- Restart services after code deployment

### 6. **Verification**
To verify the server is running latest code:
1. Check the startup timestamp in server logs
2. Add a version endpoint (see below)
3. Check file modification times
4. Use git to verify deployed code matches repository

## Quick Reference

| Scenario | Action |
|----------|--------|
| Regular development | Use `start_server_utf8.bat` (auto-reload handles it) |
| Changes not appearing | Use `restart_server.bat` |
| Suspected cache issues | Use `fresh_start.bat` |
| After git pull | Use `restart_server.bat` |
| Production deployment | Deploy via Railway/process manager, ensure restart |

## Troubleshooting

**Issue:** Changes not appearing
1. Check if server is actually running
2. Check server logs for reload messages
3. Clear cache: `restart_server.bat`
4. Verify file was saved
5. Check for syntax errors preventing reload

**Issue:** Server won't start
1. Check port 8000 is not in use
2. Check Python version compatibility
3. Check dependencies are installed
4. Check for syntax errors in code



