#!/usr/bin/env python3
"""Count failed SSH logins by source IP and username from a journalctl export."""
import re
import sys
from collections import Counter

PATTERN = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\S+)")


def main(path):
    by_ip, by_user = Counter(), Counter()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = PATTERN.search(line)
            if match:
                user, ip = match.groups()
                by_user[user] += 1
                by_ip[ip] += 1

    print(f"Total failed logins: {sum(by_ip.values())}\n")
    print("By source IP:")
    for ip, count in by_ip.most_common():
        print(f"  {ip:<20} {count}")
    print("\nBy username:")
    for user, count in by_user.most_common():
        print(f"  {user:<20} {count}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 failed_logins.py <logfile>")
    main(sys.argv[1])
