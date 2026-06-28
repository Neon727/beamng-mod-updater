"""Tests for the pure helpers in the BeamNG client."""

from __future__ import annotations

import pytest

from beamng_mod_updater.beamng import get_download_path, get_filename_from_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.beamng.com/resources/123/download/my-mod.zip", "my-mod.zip"),
        ("https://www.beamng.com/attachments/file.zip?token=abc", "file.zip"),
        ("https://example.com/file.zip", "file.zip"),
    ],
)
def test_get_filename_from_url(url: str, expected: str) -> None:
    assert get_filename_from_url(url) == expected


def test_get_download_path_extracts_href() -> None:
    html = (
        '<a class="button" href="resources/some-mod.123/download">'
        '<small class="minorText">Updated 2 days ago</small></a>'
    )
    assert get_download_path(html) == "resources/some-mod.123/download"


def test_get_download_path_raises_when_button_missing() -> None:
    with pytest.raises(ValueError, match="download button"):
        get_download_path("<html><body>No button here</body></html>")
