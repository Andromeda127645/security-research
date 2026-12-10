# Linux Logs and Python: Detecting Brute-Force Logins and Cron Persistence

## What I did (as the "attacker")
- Started SSH on Kali and attacked it from the same machine
- 3 wrong passwords for a real user (`kali`)
- 2 attempts against a user that doesn't exist (`fakeuser`)
- 1 successful login (the "break-in")
- Added a cron job that runs every 5 minutes (Linux's version of a scheduled task)

![Attacker actions](01-attacker-actions.png)

## What the logs showed (as the investigator)

**SSH logins** (`journalctl -u ssh`):
- `Failed password for kali`: right user, wrong password
- `Failed password for invalid user fakeuser`: username doesn't exist, which is what username-guessing looks like
- `Accepted password for kali`: the successful login after the failures, which is the pattern that should worry you most

![SSH logins](02-ssh-logins.png)

**Persistence and open ports** (`crontab -l`, `ss -tlnp`):
- `*/5 * * * * touch /tmp/persist_test`: cron format is minute, hour, day, month, weekday, so this runs every 5 minutes, forever
- Port 22 = SSH. Port 3000 shows as `docker-proxy`, which is actually Juice Shop running in a container. The process on a port doesn't always tell you what's really behind it (`docker ps` does).

![Cron and ports](03-cron-and-ports.png)

## Automating it with Python
[`failed_logins.py`](failed_logins.py) reads an exported SSH log, uses a regex to find failed logins, and counts them by source IP and username.

    journalctl -u ssh --no-pager > ssh.log
    python3 failed_logins.py ssh.log

![Python output](04-python-output.png)

## Takeaways
- **Failures followed by a success** from the same source is the classic brute-force pattern worth escalating.
- **"Invalid user" vs. wrong password** tells you whether an attacker is guessing usernames or already knows a valid one. That's the same idea as the Windows sub-status codes (0xC0000064 vs. 0xC000006A) in Lab 2.
- **The source IP showed as `::1`**, the IPv6 form of localhost, not `127.0.0.1`. When searching logs for an IP, check both IPv4 and IPv6 forms, or you can miss everything.
- On a real internet-facing server, this script would show which IPs are brute-forcing you in seconds instead of scrolling through thousands of log lines.
