from __future__ import annotations

import os

import pytest
from playwright.sync_api import Page, expect

from .visual_snapshots import assert_locator_snapshot, assert_page_snapshot


def test_login_page_full_snapshot(
    open_login_page: Page, pytestconfig: pytest.Config, snapshot_profile: str
) -> None:
    assert_page_snapshot(
        open_login_page,
        "login-page-full.png",
        pytestconfig,
        snapshot_profile,
        full_page=True,
    )


def test_login_panel_snapshot(
    open_login_page: Page, pytestconfig: pytest.Config, snapshot_profile: str
) -> None:
    login_panel = open_login_page.locator("#login")
    assert_locator_snapshot(login_panel, "login-panel.png", pytestconfig, snapshot_profile)


def test_invalid_login_hybrid_assertions(
    page: Page, pytestconfig: pytest.Config, snapshot_profile: str
) -> None:
    page.goto("https://the-internet.herokuapp.com/login")
    page.wait_for_load_state("networkidle")

    page.locator("#username").fill("not-a-real-user")
    page.locator("#password").fill("invalid-password")
    page.get_by_role("button", name="Login").click()

    # Functional assertion plus a targeted visual assertion on the error message.
    flash = page.locator("#flash")
    expect(flash).to_contain_text("Your username is invalid!")
    assert_locator_snapshot(flash, "invalid-login-flash.png", pytestconfig, snapshot_profile)


def test_successful_login_if_credentials_present(
    page: Page, pytestconfig: pytest.Config, snapshot_profile: str
) -> None:
    username = os.getenv("VISUAL_USERNAME")
    password = os.getenv("VISUAL_PASSWORD")

    if not username or not password:
        pytest.skip("Set VISUAL_USERNAME and VISUAL_PASSWORD to run this scenario")

    page.goto("https://the-internet.herokuapp.com/login")
    page.wait_for_load_state("networkidle")

    page.locator("#username").fill(username)
    page.locator("#password").fill(password)
    page.get_by_role("button", name="Login").click()

    expect(page).to_have_url("https://the-internet.herokuapp.com/secure")
    secure_area = page.locator("#content")
    expect(secure_area).to_contain_text("Welcome to the Secure Area.")
    assert_locator_snapshot(secure_area, "secure-area.png", pytestconfig, snapshot_profile)
