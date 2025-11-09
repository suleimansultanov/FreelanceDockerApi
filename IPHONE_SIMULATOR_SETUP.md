# iPhone Simulator Connection Guide

## Problem
The iPhone simulator is getting a 503 error when trying to connect to the API at `172.20.10.11:8000`.

## Solution

### Option 1: Use localhost (Recommended)
iPhone simulators share the Mac's network stack, so you can use `localhost` directly:

**In your iOS app code:**
```swift
let baseURL = "http://localhost:8000"
// or
let baseURL = "http://127.0.0.1:8000"
```

### Option 2: Use Mac's IP Address
Your Mac's IP address on the WiFi network is: **192.168.2.159**

**In your iOS app code:**
```swift
let baseURL = "http://192.168.2.159:8000"
```

### Option 3: Handle Both (Best Practice)
```swift
#if targetEnvironment(simulator)
    let baseURL = "http://localhost:8000"
#else
    let baseURL = "http://192.168.2.159:8000"  // Use your Mac's IP for physical device
#endif
```

## Testing

1. **Verify API is running:**
   ```bash
   curl http://localhost:8000/tasks/
   ```

2. **Check API documentation:**
   Open in browser: http://localhost:8000/docs

3. **Test from simulator:**
   - Use `localhost:8000` or `127.0.0.1:8000`
   - Don't use `172.20.10.11:8000` (this is not the correct address)

## Common Issues

### Issue: "unreachable through proxy"
- **Cause:** The simulator is trying to use a proxy or wrong IP
- **Fix:** Use `localhost:8000` instead of an IP address

### Issue: Connection timeout
- **Cause:** Docker container not running
- **Fix:** Check with `docker-compose ps` and restart if needed

### Issue: CORS errors
- **Cause:** Already configured in `main.py` with `allow_origins=["*"]`
- **Note:** CORS is only relevant for web browsers, not native iOS apps

## For Physical iPhone Device

If you want to test on a physical iPhone device:

1. Make sure your iPhone and Mac are on the same WiFi network
2. Use your Mac's IP address: `http://192.168.2.159:8000`
3. Make sure port 8000 is not blocked by firewall

## API Endpoints

- Base URL: `http://localhost:8000`
- Tasks: `GET http://localhost:8000/tasks/`
- Register: `POST http://localhost:8000/auth/register`
- Login: `POST http://localhost:8000/auth/token`
- Messages: `GET http://localhost:8000/messages/{receiver_id}`
- Users: `GET http://localhost:8000/users/search?q=username`

## Quick Test

Test the API from terminal:
```bash
# Get all tasks
curl http://localhost:8000/tasks/

# Register a user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=testpass"

# Login
curl -X POST "http://localhost:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=testpass"
```

