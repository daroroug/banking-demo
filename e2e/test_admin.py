from playwright.sync_api import Page, expect


def test_admin_login(page: Page, base_url):
    """Admin can log into Django admin panel."""
    page.goto(f"{base_url}/admin/login/")
    page.fill('input[name="username"]', "admin@bank.com")
    page.fill('input[name="password"]', "admin123")
    page.click('input[type="submit"]')
    expect(page).to_have_url(f"{base_url}/admin/")
