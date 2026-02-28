from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageChops
from playwright.sync_api import Locator, Page


SNAPSHOT_DIR = Path(__file__).parent / "snapshots"
ARTIFACTS_DIR = Path("test-results") / "visual"


def _write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _count_diff_pixels(expected: Image.Image, actual: Image.Image) -> int:
    diff = ImageChops.difference(expected, actual)
    raw = memoryview(diff.tobytes())
    channels = len(diff.getbands())
    return sum(1 for i in range(0, len(raw), channels) if any(raw[i : i + channels]))


def _assert_against_baseline(
    actual_bytes: bytes,
    name: str,
    pytestconfig: pytest.Config,
    snapshot_profile: str,
    *,
    max_diff_pixels: int = 0,
    max_diff_ratio: float = 0.0,
) -> None:
    baseline_path = SNAPSHOT_DIR / snapshot_profile / name
    actual_path = ARTIFACTS_DIR / snapshot_profile / "actual" / name
    diff_path = ARTIFACTS_DIR / snapshot_profile / "diff" / name

    _write_bytes(actual_path, actual_bytes)

    update_snapshots = bool(pytestconfig.getoption("--update-snapshots"))

    if update_snapshots or not baseline_path.exists():
        _write_bytes(baseline_path, actual_bytes)
        return

    expected_img = Image.open(baseline_path).convert("RGBA")
    actual_img = Image.open(actual_path).convert("RGBA")

    if expected_img.size != actual_img.size:
        pytest.fail(
            f"Snapshot size mismatch for {name}: expected {expected_img.size}, got {actual_img.size}. "
            f"Use --update-snapshots if this change is intentional."
        )

    diff_pixels = _count_diff_pixels(expected_img, actual_img)
    total_pixels = expected_img.size[0] * expected_img.size[1]
    diff_ratio = diff_pixels / total_pixels if total_pixels else 0.0

    if diff_pixels > max_diff_pixels and diff_ratio > max_diff_ratio:
        diff_img = ImageChops.difference(expected_img, actual_img)
        diff_path.parent.mkdir(parents=True, exist_ok=True)
        diff_img.save(diff_path)
        pytest.fail(
            f"Snapshot mismatch for {name}: {diff_pixels} pixels differ "
            f"({diff_ratio:.4%}), allowed <= {max_diff_pixels} pixels or <= {max_diff_ratio:.4%}. "
            f"See {actual_path} and {diff_path}."
        )


def assert_page_snapshot(
    page: Page,
    name: str,
    pytestconfig: pytest.Config,
    snapshot_profile: str,
    *,
    full_page: bool = False,
    max_diff_pixels: int = 0,
    max_diff_ratio: float = 0.0,
) -> None:
    actual_bytes = page.screenshot(full_page=full_page, animations="disabled")
    _assert_against_baseline(
        actual_bytes,
        name,
        pytestconfig,
        snapshot_profile,
        max_diff_pixels=max_diff_pixels,
        max_diff_ratio=max_diff_ratio,
    )


def assert_locator_snapshot(
    locator: Locator,
    name: str,
    pytestconfig: pytest.Config,
    snapshot_profile: str,
    *,
    max_diff_pixels: int = 0,
    max_diff_ratio: float = 0.0,
) -> None:
    actual_bytes = locator.screenshot(animations="disabled")
    _assert_against_baseline(
        actual_bytes,
        name,
        pytestconfig,
        snapshot_profile,
        max_diff_pixels=max_diff_pixels,
        max_diff_ratio=max_diff_ratio,
    )
