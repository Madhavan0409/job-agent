# Use it as an app (PC and mobile)

The agent is a local web application. That is deliberate: it reads your CV,
approves applications and stores personal data in SQLite on your machine. You
can still use it like an installed app on both PC and phone.

## PC (Windows)

1. Start the dashboard:
   ```powershell
   cd "C:\Users\cmadh\OneDrive\Documents\Default Project\job-agent-integrated"
   powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1 -Open
   ```
2. In Edge or Chrome, open <http://127.0.0.1:8077/>.
3. Click **Install** in the address bar (Edge: Apps icon → *Install this site as an app*;
   Chrome: install icon or menu → *Cast, save and share* → *Install page as app*).
   It gets its own window, icon and Start-menu entry.
4. Optional: create a desktop shortcut that starts the server and opens it:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\install_app_shortcut.ps1
   # or -StartMenu for the Start menu instead of the desktop
   ```

Installed on `localhost`, the app works fully, including the service worker,
because `localhost` is treated as a secure context.

## Mobile (Android / iPhone)

The phone cannot run this Python server by itself, so it connects to the PC
over your local network.

1. Find the PC's LAN address: `ipconfig` → IPv4 address (for example `192.168.1.20`).
2. Generate a long token and start the server on the network:
   ```powershell
   $env:ALLOW_REMOTE_UI = "1"
   $env:REMOTE_UI_TOKEN = "replace-with-a-long-random-token"
   python -m app.cli serve --host 0.0.0.0 --port 8077
   ```
3. On the phone, open `http://192.168.1.20:8077/?token=replace-with-a-long-random-token`.
   The token is stored in an HttpOnly cookie, so later visits can use the plain URL.
4. Use the browser menu → **Add to Home Screen**. You get an app icon and a
   full-screen window.

### Honest limits on mobile

- **No token, no access.** Remote clients are refused unless `ALLOW_REMOTE_UI=1`
  *and* `REMOTE_UI_TOKEN` is set. Never expose the dashboard on a network you do
  not trust: it can read documents and approve applications.
- **HTTP is not HTTPS.** Browsers only allow a service worker (true offline
  install) on HTTPS or `localhost`. Over a plain LAN address the home-screen
  shortcut works, but offline caching does not.
- **iPhone cannot run the backend.** Only the LAN/PWA route applies.
- **Android with Termux** can run the server on the phone itself:
  ```bash
  pkg install python git
  cd job-agent-integrated
  pip install -r requirements.txt
  python -m app.cli serve --port 8077
  ```
  Then open <http://127.0.0.1:8077/> in the phone browser, which *is* a secure
  context, so the full install works. Heavy dependencies (Playwright) are
  optional for browsing and coaching.

## What is cached

Only static assets (`style.css`, `app.js`, icons) are cached by the service
worker. HTML and API responses are never cached: they can contain personal
documents, applications and approval decisions.

## Stop the app

Press **Ctrl+C** in the PowerShell window running the server. If it was started
in the background:

```powershell
Get-NetTCPConnection -LocalPort 8077 -State Listen | Select-Object OwningProcess
Stop-Process -Id <OwningProcess> -Force
```
