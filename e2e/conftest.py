import pytest
from playwright.sync_api import Page

DEMO_USER = {
    "email": "alice@demo.com",
    "password": "demo1234",
}

ADMIN_USER = {
    "email": "admin@bank.com",
    "password": "admin123",
}


@pytest.fixture
def logged_in_page(page: Page, base_url):
    """Log in as the demo user and return the page."""
    page.goto(f"{base_url}/accounts/login/")
    page.fill('input[name="username"]', DEMO_USER["email"])
    page.fill('input[name="password"]', DEMO_USER["password"])
    page.click('button[type="submit"], input[type="submit"]')
    page.wait_for_url(f"**/*")
    return page
