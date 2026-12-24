# Windows Setup: Punter + Cloudflare Tunnel (No Docker, Free)

This runs the Punter backend on your Windows laptop and connects it to **`https://footballbettingoddstoday.com/book-bet/`** using a free named Cloudflare Tunnel.

## 1. Install Python & Playwright (one-time)

Open **PowerShell** inside the `punter` folder and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\playwright.exe install chromium
```

If you don't have a `.env` file yet, copy `.env.example` to `.env` and confirm `HEADLESS=true` (you can leave `ANTHROPIC_API_KEY` empty unless you want the prose fallback).

Quick local test: double-click `start_punter.bat` and open `http://127.0.0.1:8000/book-bet/` in your browser.

---

## 2. Install & create a named Cloudflare Tunnel (one-time)

Install `cloudflared`:

```powershell
winget install --id Cloudflare.cloudflared
```

Log in to your Cloudflare account (opens a browser to select `footballbettingoddstoday.com`):

```powershell
cloudflared tunnel login
```

Create a permanent tunnel named `punter`:

```powershell
cloudflared tunnel create punter
```

Copy the **Tunnel ID** (a UUID like `a1b2c3d4-...`) printed by that command.

Route a dedicated hostname to the tunnel (your Worker will proxy `/book-bet/*` to this):

```powershell
cloudflared tunnel route dns punter punter-origin.footballbettingoddstoday.com
```

Create `%USERPROFILE%\.cloudflared\config.yml` with the following contents (replace `YOUR_TUNNEL_ID` and `YOUR_WINDOWS_USER`):

```yaml
tunnel: YOUR_TUNNEL_ID
credentials-file: C:\Users\YOUR_WINDOWS_USER\.cloudflared\YOUR_TUNNEL_ID.json

ingress:
  - hostname: punter-origin.footballbettingoddstoday.com
    service: http://127.0.0.1:8000
  - service: http_status:404
```

---

## 3. Connect your Cloudflare Worker (one-time)

In your existing `footballbettingoddstoday.com` Worker:

1. Add a variable in Cloudflare Dashboard (or `wrangler.toml`):
   - `PUNTER_ORIGIN` = `https://punter-origin.footballbettingoddstoday.com`
2. Add the helper from `cloudflare-worker-proxy.js` and call it at the top of your Worker's `fetch()` handler:
   ```js
   const proxied = await maybeProxyBookBet(request, env);
   if (proxied) return proxied;
   ```
3. Add a menu link on your main site:
   ```html
   <a href="/book-bet/">Book Bet</a>
   ```
4. Deploy the Worker.

---

## 4. Running it day-to-day

Whenever you want `/book-bet/` live, double-click both:
1. **`start_punter.bat`** (runs FastAPI + Playwright on `127.0.0.1:8000`)
2. **`start_tunnel.bat`** (connects `punter-origin.footballbettingoddstoday.com` to it)

Then visit `https://footballbettingoddstoday.com/book-bet/`.

### Tips
- **Laptop sleep:** Set Windows Power & Sleep to *Never* while plugged in, otherwise the tunnel drops when the laptop sleeps.
- **No `--reload`:** `start_punter.bat` intentionally runs `uvicorn` without `--reload` so Playwright gets the Windows `ProactorEventLoop` it needs.
- **Security:** Binding to `127.0.0.1` means nothing on your local network can reach port 8000 directly—only the Cloudflare Tunnel can.
