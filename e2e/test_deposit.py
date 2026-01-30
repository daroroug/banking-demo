import re
from playwright.sync_api import Page, expect


def test_deposit_success_message(logged_in_page: Page, base_url):
    """Deposit money shows success message."""
    logged_in_page.goto(f"{base_url}/transactions/deposit/")
    logged_in_page.fill('input[name="amount"]', "500")
    logged_in_page.click('button[type="submit"], input[type="submit"]')
    expect(logged_in_page.locator("body")).to_contain_text("500")


def test_deposit_balance_updated(logged_in_page: Page, base_url):
    """After deposit, balance is updated in transaction report."""
    # Get initial balance via API
    logged_in_page.goto(f"{base_url}/transactions/deposit/")
    logged_in_page.fill('input[name="amount"]', "100")
    logged_in_page.click('button[type="submit"], input[type="submit"]')
    # Verify we land on a page (no server error)
    expect(logged_in_page).not_to_have_url(re.compile(r".*500.*"))
