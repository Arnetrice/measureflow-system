# PWA Device Compatibility Guide

## Overview

Your STH ERP Progressive Web App is compatible with a wide range of devices and browsers. Below is a comprehensive compatibility matrix.

---

## ✅ Full Support (Install + Offline + All Features)

### Desktop

| Platform | Browser | Install | Offline | Push Notifications | Notes |
|----------|---------|---------|---------|-------------------|-------|
| **Windows 10/11** | Chrome 67+ | ✅ | ✅ | ✅ | Full support |
| **Windows 10/11** | Edge 79+ | ✅ | ✅ | ✅ | Full support |
| **Windows 10/11** | Opera 64+ | ✅ | ✅ | ✅ | Full support |
| **macOS** | Chrome 67+ | ✅ | ✅ | ✅ | Full support |
| **macOS** | Edge 79+ | ✅ | ✅ | ✅ | Full support |
| **Linux** | Chrome 67+ | ✅ | ✅ | ✅ | Full support |
| **Linux** | Edge 79+ | ✅ | ✅ | ✅ | Full support |
| **ChromeOS** | Chrome 67+ | ✅ | ✅ | ✅ | Full support |

### Mobile

| Platform | Browser | Install | Offline | Push Notifications | Notes |
|----------|---------|---------|---------|-------------------|-------|
| **Android 5.0+** | Chrome 67+ | ✅ | ✅ | ✅ | Full support, best experience |
| **Android 5.0+** | Edge 79+ | ✅ | ✅ | ✅ | Full support |
| **Android 5.0+** | Opera 64+ | ✅ | ✅ | ✅ | Full support |
| **Android 5.0+** | Samsung Internet 10+ | ✅ | ✅ | ✅ | Full support |
| **Android 5.0+** | Firefox 68+ | ✅ | ✅ | ⚠️ | Install via "Add to Home Screen" |

---

## ⚠️ Partial Support (Install + Offline, Limited Features)

### Mobile

| Platform | Browser | Install | Offline | Push Notifications | Notes |
|----------|---------|---------|---------|-------------------|-------|
| **iOS 11.3+** | Safari | ✅ | ✅ | ❌ | Add to Home Screen only |
| **iOS 11.3+** | Chrome | ⚠️ | ✅ | ❌ | Uses Safari engine, Add to Home Screen |
| **iOS 11.3+** | Edge | ⚠️ | ✅ | ❌ | Uses Safari engine, Add to Home Screen |
| **iOS 11.3+** | Firefox | ⚠️ | ✅ | ❌ | Uses Safari engine, Add to Home Screen |
| **iPadOS 13+** | Safari | ✅ | ✅ | ❌ | Add to Home Screen only |

### Desktop

| Platform | Browser | Install | Offline | Push Notifications | Notes |
|----------|---------|---------|---------|-------------------|-------|
| **macOS** | Safari 11.1+ | ⚠️ | ✅ | ❌ | Limited PWA support |
| **Windows/macOS/Linux** | Firefox 90+ | ⚠️ | ✅ | ⚠️ | Install via "Add to Home Screen" |

---

## ❌ No PWA Support (Web Access Only)

| Platform | Browser | Web Access | Notes |
|----------|---------|------------|-------|
| **All Platforms** | Internet Explorer | ✅ | No PWA features, basic web access only |
| **iOS** | Any browser (pre-iOS 11.3) | ✅ | No PWA support |
| **Android** | Any browser (pre-Android 5.0) | ✅ | No PWA support |

---

## Installation Methods by Device

### Desktop (Windows/macOS/Linux)

**Chrome/Edge:**
1. Visit the app in browser
2. Look for **install icon** in address bar (⊕ or ⬇)
3. Click icon → "Install" → App appears in Applications/Start Menu
4. OR: Menu (⋮) → "Install STH ERP" / "Apps" → "Install this site as an app"

**Firefox:**
1. Visit the app
2. Menu (☰) → "Install" or "Add to Home Screen"
3. OR: Use the install prompt banner on the page

### Mobile (Android)

**Chrome:**
1. Visit the app
2. Tap **install banner** that appears at bottom
3. OR: Menu (⋮) → "Install app" or "Add to Home Screen"
4. App icon appears on home screen
5. Opens in full-screen mode like native app

**Samsung Internet:**
1. Visit the app
2. Menu (≡) → "Add page to" → "Home screen"
3. OR: Use install prompt banner

**Firefox:**
1. Visit the app
2. Menu (⋮) → "Install"
3. Tap "Add to Home Screen"

### Mobile (iOS/iPadOS)

**Safari (All iOS Browsers):**
1. Visit the app in Safari
2. Tap **Share button** (□ with arrow)
3. Scroll down → "Add to Home Screen"
4. Edit name if desired → "Add"
5. App icon appears on home screen

**Note:** iOS requires Safari for installation. Other browsers (Chrome, Firefox, Edge) on iOS use Safari's engine and must install via Safari's "Add to Home Screen" feature.

---

## Feature Availability

### Service Worker Features

| Feature | Chrome/Edge | Safari iOS | Firefox | Opera | Samsung |
|---------|-------------|-----------|---------|-------|---------|
| **Offline Caching** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Background Sync** | ✅ | ❌ | ⚠️ | ✅ | ✅ |
| **Push Notifications** | ✅ | ❌ | ⚠️ | ✅ | ✅ |
| **Periodic Sync** | ✅ | ❌ | ❌ | ✅ | ✅ |

### Display Modes

| Mode | Chrome/Edge | Safari iOS | Firefox | Opera | Samsung |
|------|-------------|-----------|---------|-------|---------|
| **Standalone** (Full-screen) | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| **Minimal UI** | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| **Browser** | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## Recommended Devices & Browsers

### Best Experience (All Features)

1. **Android + Chrome** - Full PWA support with all features
2. **Windows/macOS + Chrome** - Full desktop PWA experience
3. **Windows/macOS + Edge** - Full desktop PWA experience

### Good Experience (Most Features)

4. **iOS + Safari** - Install works, offline works, no push notifications
5. **Android + Samsung Internet** - Full support on Samsung devices
6. **Desktop + Opera** - Full support

### Basic Experience (Web Access)

7. **Any modern browser** - Web access works, no install

---

## Testing & Verification

### How to Check if PWA is Installed

**Desktop:**
- Windows: Check Start Menu or Apps & Features
- macOS: Check Applications folder or Launchpad
- Linux: Check application menu

**Mobile:**
- Android: Check app drawer
- iOS: Check home screen

### How to Verify Offline Mode

1. Install the app
2. Open the app
3. Navigate to a few pages
4. Turn on **Airplane Mode** or disconnect WiFi
5. Try navigating - cached pages should load
6. Try accessing new content - offline page should appear

### How to Check Service Worker Status

**Chrome/Edge DevTools:**
1. Press F12
2. Go to "Application" tab
3. Click "Service Workers" in sidebar
4. Should show "activated" status

---

## Requirements for Installation

### Minimum Requirements

✅ HTTPS connection (or localhost for development)
✅ Valid manifest.json with required fields
✅ Service worker registered
✅ At least 2 valid icons (192x192 and 512x512)
✅ User engagement with the site

### Your App Has

✅ HTTPS (Railway deployment)
✅ Complete manifest.json
✅ Registered service worker
✅ 12 icon sizes (72px to 512px)
✅ Maskable icons for Android
✅ Offline page
✅ Caching strategy

---

## Known Limitations by Platform

### iOS Limitations

- ❌ No push notifications
- ❌ No background sync
- ❌ Limited storage quota (50MB)
- ⚠️ Must use Safari for installation
- ⚠️ App can be removed from cache if not used
- ⚠️ No install prompt banner (manual "Add to Home Screen")

### Desktop Safari Limitations

- ⚠️ Limited PWA support
- ❌ No install prompt
- ⚠️ Service worker support basic

### Firefox Limitations

- ⚠️ Install prompt may not appear automatically
- ⚠️ Push notifications have limited support
- ⚠️ Background sync not fully supported

---

## Troubleshooting

### Install Prompt Doesn't Appear

**Possible Causes:**
1. Already installed
2. Previously dismissed (check localStorage)
3. Not enough user engagement
4. Incognito/Private mode
5. Browser doesn't support install prompts

**Solutions:**
- Clear browser cache and localStorage
- Use regular browser window (not incognito)
- Interact with site more (click around)
- Check browser compatibility above
- Use manual install method (see Installation Methods)

### App Won't Work Offline

**Possible Causes:**
1. Service worker not registered
2. Cache not populated yet
3. Browser doesn't support service workers

**Solutions:**
- Check service worker status in DevTools
- Visit pages while online first (to cache them)
- Use supported browser (see Full Support list)
- Clear cache and re-register service worker

---

## Statistics & Market Share

### Browser Market Share (2024)

**Desktop:**
- Chrome: ~65%
- Edge: ~13%
- Safari: ~9%
- Firefox: ~7%
- **PWA Support: ~78%** ✅

**Mobile:**
- Chrome (Android): ~45%
- Safari (iOS): ~27%
- Samsung Internet: ~6%
- Edge Mobile: ~3%
- **PWA Support: ~75%** ✅

### Platform Coverage

Your STH ERP PWA works on:
- ✅ **~95%** of desktop users (with some limitations)
- ✅ **~85%** of mobile users (with iOS limitations)
- ✅ **100%** can access as web app

---

## Summary

### ✅ Works Great On:
- Android phones/tablets (Chrome, Edge, Samsung Internet, Opera)
- Windows PCs (Chrome, Edge, Opera)
- macOS (Chrome, Edge)
- Linux (Chrome, Edge)
- ChromeOS

### ⚠️ Works with Limitations On:
- iOS devices (Safari - install via Add to Home Screen)
- macOS (Safari - basic support)
- Desktop (Firefox - manual installation)

### ❌ No PWA Features:
- Internet Explorer
- Very old browsers (pre-2018)

### Recommended:
For best experience, recommend users:
1. **Android**: Use Chrome
2. **iOS**: Use Safari → Add to Home Screen
3. **Windows/Mac**: Use Chrome or Edge

---

**Last Updated:** 2025-11-09
**STH ERP Version:** 1.0.0
