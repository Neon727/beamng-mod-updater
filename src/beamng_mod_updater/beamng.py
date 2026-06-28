"""Minimal async client for the BeamNG.drive mod repository.

The public site does not expose an official API, so this client scrapes the
resource page to discover the current download URL and then streams the file.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass
from types import TracebackType
from typing import Any, Literal
from urllib.parse import urlparse

from bs4 import BeautifulSoup, Tag
from curl_cffi.requests import AsyncSession

HttpMethod = Literal["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD", "TRACE", "PATCH"]


def get_filename_from_url(url: str) -> str:
    """Return the trailing filename component of a URL path."""
    return urlparse(url).path.rsplit("/", 1)[-1]


def get_download_path(html: str | bytes) -> str:
    """Parse a resource page and return the relative download path.

    Raises:
        ValueError: if the download button cannot be located in the page.
    """
    soup = BeautifulSoup(html, "html.parser")
    minor_text = soup.find("small", class_="minorText")
    parent = minor_text.parent if isinstance(minor_text, Tag) else None
    if parent is None:
        raise ValueError("Could not locate the download button on the resource page")

    href = parent.get("href")
    if not href:
        raise ValueError("The download button is missing an href attribute")
    return str(href)


@dataclass(slots=True)
class DownloadResponse:
    """A streamed download: an async chunk iterator plus the resolved filename."""

    content: AsyncIterator[bytes]
    filename: str


class AsyncSessionWrapper:
    """Thin wrapper that raises for HTTP errors on every request."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def request(self, method: HttpMethod, url: str, **kwargs: Any):
        response = await self._session.request(method, url, **kwargs)
        response.raise_for_status()
        return response

    async def close(self) -> None:
        await self._session.close()


class BeamNG:
    """Entry point for talking to the BeamNG.drive website."""

    def __init__(self, base_url: str = "https://www.beamng.com") -> None:
        self.base_url = base_url.rstrip("/")
        self.session = AsyncSessionWrapper(AsyncSession(impersonate="chrome"))
        self.resources = Resources(self)

    async def __aenter__(self) -> BeamNG:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self.session.close()


class Resources:
    """Factory for individual resource handles."""

    def __init__(self, beamng: BeamNG, path: str = "/resources") -> None:
        self.beamng = beamng
        self.path = path

    def get(self, resource_id: int) -> Resource:
        return Resource(resource_id, self)


class Resource:
    """A single mod resource on the BeamNG.drive repository."""

    def __init__(self, resource_id: int, resources: Resources) -> None:
        self.resource_id = resource_id
        self.resources = resources

    async def _get_download_url(self) -> str:
        beamng = self.resources.beamng
        url = f"{beamng.base_url}{self.resources.path}/{self.resource_id}"
        response = await beamng.session.request("GET", url)
        download_path = get_download_path(response.content)
        return f"{beamng.base_url}/{download_path.lstrip('/')}"

    async def download(self) -> DownloadResponse:
        """Resolve the latest download URL and start streaming the file."""
        beamng = self.resources.beamng
        download_url = await self._get_download_url()
        response = await beamng.session.request("GET", download_url, stream=True)
        filename = get_filename_from_url(response.url)
        return DownloadResponse(content=response.aiter_content(), filename=filename)
