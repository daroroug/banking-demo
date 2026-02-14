#!/usr/bin/env python3
"""
Concurrent load test for the banking system demo.
Multi-threaded stress test with latency percentiles and race condition detection.

Usage:
    python3 concurrent_load_test.py [--threads 10] [--rounds 200] [--base-url http://localhost:8000]
"""

import argparse
import random
import statistics
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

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

# Thread-safe counters
lock = threading.Lock()
stats = defaultdict(int)
latencies = []
active_accounts = defaultdict(int)  # track concurrent access per user
race_conditions = []


def get_csrf_token(session, url):
    resp = session.get(url)
    if "csrfmiddlewaretoken" in resp.text:
        start = resp.text.index('name="csrfmiddlewaretoken" value="') + len('name="csrfmiddlewaretoken" value="')
        end = resp.text.index('"', start)
        return resp.text[start:end]
    return None


def login(session, base_url, email):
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


def do_transaction(base_url, round_num, total_rounds):
    """Execute a single transaction (login + deposit/withdraw). Returns latency in ms."""
    user_email = random.choice(DEMO_USERS)
    session = requests.Session()
    start = time.monotonic()

    # Track concurrent account access
    with lock:
        active_accounts[user_email] += 1
        if active_accounts[user_email] > 1:
            race_conditions.append(
                f"Round {round_num}: {user_email} accessed by {active_accounts[user_email]} threads simultaneously"
            )

    try:
        if not login(session, base_url, user_email):
            with lock:
                stats["login_fail"] += 1
            return None

        if random.random() < 0.6:
            amount = random.randint(1, 100) * 100
            url = f"{base_url}/transactions/deposit/"
            csrf = get_csrf_token(session, url)
            if not csrf:
                with lock:
                    stats["deposits_fail"] += 1
                return None
            resp = session.post(url, data={
                "csrfmiddlewaretoken": csrf,
                "amount": str(amount),
                "transaction_type": "1",
            }, allow_redirects=True)
            ok = resp.status_code == 200 and "successfully" in resp.text.lower()
            with lock:
                stats["deposits_ok" if ok else "deposits_fail"] += 1
        else:
            amount = random.randint(1, 50) * 100
            url = f"{base_url}/transactions/withdraw/"
            csrf = get_csrf_token(session, url)
            if not csrf:
                with lock:
                    stats["withdrawals_fail"] += 1
                return None
            resp = session.post(url, data={
                "csrfmiddlewaretoken": csrf,
                "amount": str(amount),
                "transaction_type": "2",
            }, allow_redirects=True)
            ok = resp.status_code == 200 and "successfully" in resp.text.lower()
            with lock:
                stats["withdrawals_ok" if ok else "withdrawals_fail"] += 1

        elapsed_ms = (time.monotonic() - start) * 1000
        with lock:
            latencies.append(elapsed_ms)
        return elapsed_ms
    finally:
        with lock:
            active_accounts[user_email] -= 1


def get_balances(base_url):
    """Get all user balances via API for drift check."""
    balances = {}
    for email in DEMO_USERS:
        try:
            resp = requests.get(
                f"{base_url}/api/account/",
                auth=(email, PASSWORD),
                timeout=10,
            )
            if resp.status_code == 200:
                balances[email] = float(resp.json()["balance"])
        except Exception:
            pass
    return balances


def run_stress_test(base_url, threads, rounds):
    print(f"Concurrent Banking Stress Test")
    print(f"  Target:  {base_url}")
    print(f"  Threads: {threads}")
    print(f"  Rounds:  {rounds}")
    print(f"  Users:   {len(DEMO_USERS)}")
    print()

    # Check server
    try:
        resp = requests.get(base_url, timeout=5)
        if resp.status_code != 200:
            print(f"Server returned {resp.status_code}. Is it running?")
            sys.exit(1)
    except requests.ConnectionError:
        print(f"Cannot connect to {base_url}. Is the server running?")
        sys.exit(1)

    # Capture pre-test balances
    print("Capturing pre-test balances...")
    pre_balances = get_balances(base_url)
    print(f"  Got balances for {len(pre_balances)} accounts")
    print()

    # Run concurrent transactions
    print(f"Running {rounds} transactions across {threads} threads...")
    start_time = time.monotonic()

    completed = 0
    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = [
            executor.submit(do_transaction, base_url, i + 1, rounds)
            for i in range(rounds)
        ]
        for future in as_completed(futures):
            completed += 1
            if completed % 50 == 0 or completed == rounds:
                print(f"  Progress: {completed}/{rounds}")

    elapsed = time.monotonic() - start_time

    # Capture post-test balances
    print()
    print("Capturing post-test balances...")
    post_balances = get_balances(base_url)

    # Calculate results
    total_tx = stats["deposits_ok"] + stats["deposits_fail"] + stats["withdrawals_ok"] + stats["withdrawals_fail"]
    ok_tx = stats["deposits_ok"] + stats["withdrawals_ok"]

    print()
    print("=" * 60)
    print("  STRESS TEST RESULTS")
    print("=" * 60)
    print()
    print(f"  Transactions:  {total_tx}")
    print(f"  Successful:    {ok_tx}")
    print(f"  Failed:        {total_tx - ok_tx}")
    print(f"  Login fails:   {stats['login_fail']}")
    print(f"  Success rate:  {ok_tx / total_tx * 100:.1f}%" if total_tx else "  No transactions")
    print()
    print(f"  Elapsed:       {elapsed:.1f}s")
    print(f"  Throughput:    {total_tx / elapsed:.1f} tx/s" if elapsed > 0 else "")
    print()

    if latencies:
        sorted_lat = sorted(latencies)
        print(f"  Latency (ms):")
        print(f"    p50:  {sorted_lat[len(sorted_lat) // 2]:.0f}")
        print(f"    p95:  {sorted_lat[int(len(sorted_lat) * 0.95)]:.0f}")
        print(f"    p99:  {sorted_lat[int(len(sorted_lat) * 0.99)]:.0f}")
        print(f"    min:  {min(sorted_lat):.0f}")
        print(f"    max:  {max(sorted_lat):.0f}")
        print(f"    mean: {statistics.mean(sorted_lat):.0f}")
    print()

    # Race condition report
    if race_conditions:
        print(f"  Race conditions detected: {len(race_conditions)}")
        for rc in race_conditions[:10]:
            print(f"    {rc}")
        if len(race_conditions) > 10:
            print(f"    ... and {len(race_conditions) - 10} more")
    else:
        print(f"  Race conditions detected: 0")
    print()

    # Balance drift check
    print(f"  Balance drift check:")
    for email in sorted(pre_balances.keys()):
        if email in post_balances:
            pre = pre_balances[email]
            post = post_balances[email]
            diff = post - pre
            print(f"    {email}: {pre:.2f} -> {post:.2f} (delta: {diff:+.2f})")
    print()
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Concurrent banking stress test")
    parser.add_argument("--threads", type=int, default=10, help="Concurrent threads (default: 10)")
    parser.add_argument("--rounds", type=int, default=200, help="Total transactions (default: 200)")
    parser.add_argument("--base-url", type=str, default="http://localhost:8000", help="Base URL")
    args = parser.parse_args()
    run_stress_test(args.base_url, args.threads, args.rounds)
