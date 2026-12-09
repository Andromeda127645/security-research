# Lab Setup: Intercepting Web Traffic with ZAP and Juice Shop

## Built
- Kali Linux VM (VMware Workstation Pro)
- ZAP 2.17 as an intercepting proxy
- OWASP Juice Shop in Docker as a legal practice target

## Problems I hit
- **Invisible mouse cursor in Kali after full-upgrade.** Known Kali/VMware bug: Kali's
  `modesetting` driver wasn't rendering the hardware cursor. Fixed with an Xorg config
  forcing a software cursor (`/etc/X11/xorg.conf.d/20-swcursor.conf`, `Option "SWcursor" "true"`).


## First observations in ZAP
- Juice Shop makes constant background requests (`socket.io` polling) even when idle.
- Passive scan flagged 9 alert types without any attacking, including:
  - `Access-Control-Allow-Origin: *` (overly permissive CORS)
  - Missing Content Security Policy header
  - Session ID in the URL
- An `/rest/admin/...` endpoint loaded without logging in — worth investigating later.
![History](01-zap-history.png)
![Request](02-zap-request.png)
![Response](03-zap-response.png)
![Alerts](04-zap-alerts.png)
