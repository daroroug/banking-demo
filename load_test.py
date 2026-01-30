#!/usr/bin/env python3
"""
Load test for the banking system demo.
Simulates concurrent deposits and withdrawals across demo users.

Usage:
    python load_test.py [--rounds 50] [--base-url http://localhost:8000]
"""

import argparse
import random
import sys
import time

try:
    import requests
except ImportError:
    print("Install requests: pip install requests")
    sys.exit(1)


DEMO_USERS = [
    f"{name}@demo.com"
    for name in ["alice", "bob", "carol", "david", "eve", "frank", "grace", "henry", "irene", "james"]
]
PASSWORD = "demo1234"


def get_csrf_token(session, url):
    """Extract CSRF token from a page."""
    resp = session.get(url)
    if "csrfmiddlewaretoken" in resp.text:
        start = resp.text.index('name="csrfmiddlewaretoken" value="') + len('name="csrfmiddlewaretoken" value="')
        end = resp.text.index('"', start)
        return resp.text[start:end]
    return None


def login(session, base_url, email):
    """Login a user and return True on success."""
    login_url = f"{base_url}/accounts/login/"
    csrf = get_csrf_token(session, login_url)
    if not csrf:
        return False
    resp = session.post(login_url, data={
        "csrfmiddlewaretoken": csrf,
        "username": email,
        "password": PASSWORD,
    }, allow_redirects=True)
    return resp.status_code == 200 and "logout" in resp.text.lower()


def deposit(session, base_url, amount):
    """Make a deposit. Returns True on success."""
    url = f"{base_url}/transactions/deposit/"
    csrf = get_csrf_token(session, url)
    if not csrf:
        return False
    resp = session.post(url, data={
        "csrfmiddlewaretoken": csrf,
        "amount": str(amount),
        "transaction_type": "1",
    }, allow_redirects=True)
    return resp.status_code == 200 and "successfully" in resp.text.lower()


def withdraw(session, base_url, amount):
    """Make a withdrawal. Returns True on success."""
    url = f"{base_url}/transactions/withdraw/"
    csrf = get_csrf_token(session, url)
    if not csrf:
        return False
    resp = session.post(url, data={
        "csrfmiddlewaretoken": csrf,
        "amount": str(amount),
        "transaction_type": "2",
    }, allow_redirects=True)
    return resp.status_code == 200 and "successfully" in resp.text.lower()


def run_load_test(base_url, rounds):
    print(f"Banking Load Test")
    print(f"  Target: {base_url}")
    print(f"  Rounds: {rounds}")
    print(f"  Users:  {len(DEMO_USERS)}")
    print()

    # Check server is up
    try:
        resp = requests.get(base_url, timeout=5)
        if resp.status_code != 200:
            print(f"Server returned {resp.status_code}. Is it running?")
            sys.exit(1)
    except requests.ConnectionError:
        print(f"Cannot connect to {base_url}. Is the server running?")
        sys.exit(1)

    stats = {"deposits_ok": 0, "deposits_fail": 0, "withdrawals_ok": 0, "withdrawals_fail": 0, "login_fail": 0}
    start_time = time.time()

    for round_num in range(1, rounds + 1):
        user_email = random.choice(DEMO_USERS)
        session = requests.Session()

        if not login(session, base_url, user_email):
            stats["login_fail"] += 1
            print(f"  [{round_num}/{rounds}] {user_email}: LOGIN FAILED")
            continue

        # Random action: 60% deposit, 40% withdrawal
        if random.random() < 0.6:
            amount = random.randint(1, 100) * 100  # 100 - 10000
            ok = deposit(session, base_url, amount)
            if ok:
                stats["deposits_ok"] += 1
                action = f"DEPOSIT KES {amount}"
            else:
                stats["deposits_fail"] += 1
                action = f"DEPOSIT KES {amount} FAILED"
        else:
            amount = random.randint(1, 50) * 100  # 100 - 5000
            ok = withdraw(session, base_url, amount)
            if ok:
                stats["withdrawals_ok"] += 1
                action = f"WITHDRAW KES {amount}"
            else:
                stats["withdrawals_fail"] += 1
                action = f"WITHDRAW KES {amount} FAILED"

        print(f"  [{round_num}/{rounds}] {user_email}: {action}")

    elapsed = time.time() - start_time
    total = stats["deposits_ok"] + stats["deposits_fail"] + stats["withdrawals_ok"] + stats["withdrawals_fail"]
    ok = stats["deposits_ok"] + stats["withdrawals_ok"]

    print()
    print(f"Results:")
    print(f"  Total transactions: {total}")
    print(f"  Successful:         {ok}")
    print(f"  Failed:             {total - ok}")
    print(f"  Login failures:     {stats['login_fail']}")
    print(f"  Success rate:       {ok/total*100:.1f}%" if total else "  No transactions")
    print(f"  Elapsed:            {elapsed:.1f}s")
    print(f"  Throughput:         {total/elapsed:.1f} tx/s" if elapsed > 0 else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Banking system load test")
    parser.add_argument("--rounds", type=int, default=50, help="Number of rounds (default: 50)")
    parser.add_argument("--base-url", type=str, default="http://localhost:8000", help="Base URL")
    args = parser.parse_args()
    run_load_test(args.base_url, args.rounds)
