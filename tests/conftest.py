from __future__ import annotations

import pytest
from playwright.sync_api import Page


BASE_URL = "https://the-internet.herokuapp.com/login"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--update-snapshots",
        action="store_true",
        default=False,
        help="Regenerate visual snapshot baselines.",
    )


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    # Stable context settings reduce visual flakiness across runs.
    return {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 720},
        "device_scale_factor": 1,
        "locale": "en-GB",
        "timezone_id": "Europe/London",
        "color_scheme": "light",
    }


@pytest.fixture
def snapshot_profile(pytestconfig: pytest.Config, browser_name: str) -> str:
    mode = "headed" if bool(pytestconfig.getoption("--headed")) else "headless"
    return f"{browser_name}-{mode}"


@pytest.fixture
def open_login_page(page: Page) -> Page:
    page.goto(BASE_URL)
    page.wait_for_load_state("networkidle")
    stabilize_for_visual_checks(page)
    return page


def stabilize_for_visual_checks(page: Page) -> None:
    page.emulate_media(reduced_motion="reduce")
    page.add_style_tag(
        content="""
        *, *::before, *::after {
            animation: none !important;
            transition: none !important;
            caret-color: transparent !important;
        }
        """
    )
    page.wait_for_function("() => !document.fonts || document.fonts.status === 'loaded'")
