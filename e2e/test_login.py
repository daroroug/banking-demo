import re
from playwright.sync_api import Page, expect


def test_login_valid_credentials(page: Page, base_url):
    """Login with valid demo user redirects to transaction report."""
    page.goto(f"{base_url}/accounts/login/")
    page.fill('input[name="username"]', "alice@demo.com")
    page.fill('input[name="password"]', "demo1234")
    page.click('button[type="submit"], input[type="submit"]')
    expect(page).not_to_have_url(re.compile(r".*/login/"))


def test_login_invalid_credentials(page: Page, base_url):
    """Login with bad credentials shows error."""
    page.goto(f"{base_url}/accounts/login/")
    page.fill('input[name="username"]', "bad@example.com")
    page.fill('input[name="password"]', "wrongpassword")
    page.click('button[type="submit"], input[type="submit"]')
    expect(page).to_have_url(re.compile(r".*/login/"))
