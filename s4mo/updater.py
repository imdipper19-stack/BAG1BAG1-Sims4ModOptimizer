from __future__ import annotations

import json
import re
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from s4mo import __version__


GITHUB_API = "https://api.github.com/repos/{repo}/releases/{selector}"
USER_AGENT = f"Sims4ModOptimizer/{__version__}"


@dataclass(frozen=True)
class ReleaseAsset:
    name: str
    download_url: str
    size_bytes: int = 0


@dataclass(frozen=True)
class UpdateInfo:
    current_version: str
    latest_version: str
    release_name: str
    release_url: str
    notes: str
    asset: ReleaseAsset | None
    is_prerelease: bool = False

    @property
    def is_newer(self) -> bool:
        return compare_versions(self.latest_version, self.current_version) > 0


def normalize_version(value: str) -> str:
    text = value.strip()
    if text.lower().startswith("v"):
        text = text[1:]
    return text


def version_parts(value: str) -> tuple[int, ...]:
    text = normalize_version(value)
    parts = re.findall(r"\d+", text.split("-", 1)[0])
    return tuple(int(part) for part in parts) or (0,)


def compare_versions(left: str, right: str) -> int:
    left_parts = list(version_parts(left))
    right_parts = list(version_parts(right))
    length = max(len(left_parts), len(right_parts))
    left_parts.extend([0] * (length - len(left_parts)))
    right_parts.extend([0] * (length - len(right_parts)))
    if left_parts == right_parts:
        return 0
    return 1 if left_parts > right_parts else -1


def check_github_updates(
    repo: str,
    current_version: str = __version__,
    include_prerelease: bool = False,
    timeout: int = 10,
) -> UpdateInfo:
    repo = repo.strip()
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("GitHub repo must look like owner/repository.")
    selector = "latest" if not include_prerelease else ""
    url = GITHUB_API.format(repo=repo, selector=selector).rstrip("/")
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(f"GitHub update check failed: HTTP {exc.code}") from exc
    except (OSError, URLError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"GitHub update check failed: {exc}") from exc
    if include_prerelease and isinstance(payload, list):
        if not payload:
            raise RuntimeError("GitHub update check failed: no releases found.")
        payload = payload[0]
    if not isinstance(payload, dict):
        raise RuntimeError("GitHub update check failed: invalid response.")
    return parse_github_release(payload, current_version)


def parse_github_release(payload: dict, current_version: str = __version__) -> UpdateInfo:
    tag = str(payload.get("tag_name") or payload.get("name") or "").strip()
    if not tag:
        raise RuntimeError("GitHub release does not contain tag_name.")
    assets_payload = payload.get("assets") if isinstance(payload.get("assets"), list) else []
    assets = [
        ReleaseAsset(
            name=str(asset.get("name", "")),
            download_url=str(asset.get("browser_download_url", "")),
            size_bytes=int(asset.get("size") or 0),
        )
        for asset in assets_payload
        if isinstance(asset, dict) and asset.get("browser_download_url")
    ]
    return UpdateInfo(
        current_version=normalize_version(current_version),
        latest_version=normalize_version(tag),
        release_name=str(payload.get("name") or tag),
        release_url=str(payload.get("html_url") or ""),
        notes=str(payload.get("body") or ""),
        asset=select_update_asset(assets),
        is_prerelease=bool(payload.get("prerelease")),
    )


def select_update_asset(assets: list[ReleaseAsset]) -> ReleaseAsset | None:
    if not assets:
        return None
    priority = (".exe", ".msi", ".zip")
    for suffix in priority:
        for asset in assets:
            name = asset.name.lower()
            if name.endswith(suffix) and ("setup" in name or "optimizer" in name or suffix == ".zip"):
                return asset
    return assets[0]
