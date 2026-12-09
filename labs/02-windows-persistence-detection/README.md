# Windows Persistence Detection: Do It, Then Find It

## Setup
- Windows 11 Enterprise (evaluation) VM in VMware, local lab account
- Sysmon v15 with the SwiftOnSecurity config
- Enabled auditing for scheduled-task creation (it's off by default)

## What I did (as the "attacker")
- Created a scheduled task that runs at every logon (`schtasks`)
- Created a new service (`sc.exe create`)
- Failed two logins on purpose (wrong password at the lock screen)

These are two of the most common ways attackers keep malware running after a reboot.

![Attacker commands](01-attacker-commands.png)

## What the logs showed (as the investigator)

| What I did | Event ID | Log | What it showed |
|---|---|---|---|
| Created a service | 7045 | System | Service name, file path, runs as LocalSystem |
| Created a scheduled task | 4698 | Security | Task name, author, logon trigger, command it runs |
| Wrong password x2 | 4625 | Security | Account, logon type 2 (at the keyboard), sub-status 0xC000006A (correct username, bad password) |
| Ran the commands | Sysmon 1 | Sysmon/Operational | Exact command line, user, parent process (PowerShell), integrity level (High = admin) |

## Takeaways
- **Event 7045 also logged Sysmon's own install.** Legit and malicious services look the same at first glance. You tell them apart by name, file path, timing and who installed it.
- **Scheduled-task creation (4698) isn't logged by default.** An organization without that audit setting would completely miss this persistence technique.
- **Sysmon event 1 gives the "who ran what, from where" detail** that the built-in logs don't.
- **Sysmon also caught Windows itself running `sc.exe`** as SYSTEM from `svchost.exe` (Task Scheduler). Same tool as my test, but the parent process and user show it's normal system activity, not someone at the keyboard. Parent process + user is how you separate the two.
- **There was a third failed login at 2:36 PM**, before my test, most likely a typo during setup. In a real investigation, an unexplained failure like that gets noted and confirmed, not ignored.

## Screenshots

**Service created (7045)**
![7045](02-event-7045.png)

**Scheduled task created (4698)**
![4698](03-event-4698.png)

**Failed logins (4625)**
![4625 part 1](04-event-4625-1.png)
![4625 part 2](04-event-4625-2.png)

**Sysmon process creation (event 1)**
![Sysmon event 1](05-sysmon-event1.png)
