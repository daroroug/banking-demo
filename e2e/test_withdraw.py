import re
from playwright.sync_api import Page, expect


def test_withdraw_success(logged_in_page: Page, base_url):
    """Withdraw money shows success."""
    logged_in_page.goto(f"{base_url}/transactions/withdraw/")
    logged_in_page.fill('input[name="amount"]', "100")
    logged_in_page.click('button[type="submit"], input[type="submit"]')
    expect(logged_in_page.locator("body")).to_contain_text("100")


def test_withdraw_insufficient_funds(logged_in_page: Page, base_url):
    """Withdraw more than balance shows error."""
    logged_in_page.goto(f"{base_url}/transactions/withdraw/")
    logged_in_page.fill('input[name="amount"]', "99999999")
    logged_in_page.click('button[type="submit"], input[type="submit"]')
    expect(logged_in_page.locator("body")).to_contain_text(
        re.compile(r"insufficient|balance|error", re.IGNORECASE)
    )


def test_transaction_report_shows_entries(logged_in_page: Page, base_url):
    """Transaction report page shows recent transactions."""
    logged_in_page.goto(f"{base_url}/transactions/report/")
    # The report page should have a table or list with transaction data
    expect(logged_in_page.locator("body")).to_contain_text(
        re.compile(r"deposit|withdrawal", re.IGNORECASE)
    )
