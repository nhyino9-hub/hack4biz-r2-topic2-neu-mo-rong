"""Bootstrap private dataset & SQLite DB at container startup (zero data in Git).

Supports two secure sources:
1. GitHub Private Release asset (recommended for private repos):
   - GITHUB_DATA_REPO   (e.g. "nhyino9-hub/hack4biz-r2-topic2-neu-mo-rong")
   - GITHUB_DATA_TAG    (default: "data-v1")
   - GITHUB_DATA_ASSET  (default: "dosana-data.zip")
   - GITHUB_TOKEN       (fine-grained PAT with Contents: Read-only on that repo)
2. Direct URL (e.g. Cloudflare R2 / S3 presigned URL / private link):
   - DATA_BUNDLE_URL
   - DATA_BUNDLE_BEARER_TOKEN (optional)
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parents[1]


def _safe_extract_zip(zip_path: Path, target_root: Path) -> int:
    """Extract zip safely into target_root, blocking Zip Slip path traversal."""
    root_resolved = target_root.resolve()
    extracted = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            member_name = info.filename.replace("\\", "/")
            if not member_name or member_name.startswith("/") or ".." in Path(member_name).parts:
                raise RuntimeError(f"Unsafe zip entry path rejected: {info.filename!r}")
            dest = (root_resolved / member_name).resolve()
            if dest != root_resolved and root_resolved not in dest.parents:
                raise RuntimeError(f"Zip entry escapes target root: {info.filename!r}")
            if info.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, dest.open("wb") as dst:
                while chunk := src.read(65536):
                    dst.write(chunk)
            extracted += 1
    return extracted


def _download_github_release_asset(
    *,
    repo: str,
    tag: str,
    asset_name: str,
    token: str,
    dest_path: Path,
) -> None:
    api_headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "dosana-cloud-bootstrap/1.0",
    }
    if token:
        api_headers["Authorization"] = f"Bearer {token}"

    release_url = f"https://api.github.com/repos/{repo}/releases/tags/{tag}"
    with httpx.Client(timeout=60.0, follow_redirects=False) as client:
        rel_resp = client.get(release_url, headers=api_headers)
        if rel_resp.status_code != 200:
            raise RuntimeError(
                f"GitHub release lookup failed (HTTP {rel_resp.status_code}) "
                f"for {repo} tag={tag}. Check GITHUB_DATA_REPO, GITHUB_DATA_TAG, and GITHUB_TOKEN."
            )
        release = rel_resp.json()
        assets = release.get("assets") or []
        asset = next((a for a in assets if a.get("name") == asset_name), None)
        if asset is None:
            names = [str(a.get("name")) for a in assets]
            raise RuntimeError(
                f"Asset {asset_name!r} not found in release {tag}. Available assets: {names}"
            )

        asset_api_url = str(asset["url"])
        dl_headers = {
            **api_headers,
            "Accept": "application/octet-stream",
        }
        # First hop returns a 302 signed URL; follow manually WITHOUT sending GITHUB_TOKEN to blob storage.
        hop = client.get(asset_api_url, headers=dl_headers)
        if hop.status_code in (301, 302, 303, 307, 308) and hop.headers.get("location"):
            signed_url = hop.headers["location"]
            with client.stream("GET", signed_url, follow_redirects=True) as stream_resp:
                stream_resp.raise_for_status()
                with dest_path.open("wb") as out:
                    for chunk in stream_resp.iter_bytes(65536):
                        out.write(chunk)
        elif hop.status_code == 200:
            dest_path.write_bytes(hop.content)
        else:
            raise RuntimeError(
                f"GitHub asset download failed (HTTP {hop.status_code}) for {asset_name!r}."
            )


def _download_direct_url(*, url: str, bearer_token: str, dest_path: Path) -> None:
    headers = {"User-Agent": "dosana-cloud-bootstrap/1.0"}
    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"
    with httpx.Client(timeout=120.0, follow_redirects=True) as client:
        with client.stream("GET", url, headers=headers) as resp:
            resp.raise_for_status()
            with dest_path.open("wb") as out:
                for chunk in resp.iter_bytes(65536):
                    out.write(chunk)


def bootstrap(repo_root: Path = REPO_ROOT) -> None:
    db_path = Path(
        os.environ.get(
            "B1_OUTPUT_DB",
            str(repo_root / "backend" / ".local" / "reconciliation.sqlite"),
        )
    )
    dataset_dir = Path(
        os.environ.get("B1_DATASET_DIR", str(repo_root / "backend" / "data"))
    )
    has_db = db_path.is_file()
    has_data = (dataset_dir / "data" / "sales_orders.csv").is_file()

    if has_db and has_data:
        print(f"[bootstrap] Dataset and DB already ready at {db_path}")
        return

    gh_repo = os.environ.get("GITHUB_DATA_REPO", "").strip()
    gh_tag = os.environ.get("GITHUB_DATA_TAG", "data-v1").strip() or "data-v1"
    gh_asset = os.environ.get("GITHUB_DATA_ASSET", "dosana-data.zip").strip() or "dosana-data.zip"
    gh_token = os.environ.get("GITHUB_TOKEN", "").strip()
    direct_url = os.environ.get("DATA_BUNDLE_URL", "").strip()
    direct_token = os.environ.get("DATA_BUNDLE_BEARER_TOKEN", "").strip()

    if gh_repo and gh_token:
        print(f"[bootstrap] Downloading private release asset {gh_asset} ({gh_repo}@{gh_tag})...")
        with tempfile.TemporaryDirectory() as tmp:
            zip_file = Path(tmp) / gh_asset
            _download_github_release_asset(
                repo=gh_repo,
                tag=gh_tag,
                asset_name=gh_asset,
                token=gh_token,
                dest_path=zip_file,
            )
            count = _safe_extract_zip(zip_file, repo_root)
            print(f"[bootstrap] Extracted {count} files into {repo_root}")
    elif direct_url:
        print("[bootstrap] Downloading dataset bundle from DATA_BUNDLE_URL...")
        with tempfile.TemporaryDirectory() as tmp:
            zip_file = Path(tmp) / "dosana-data.zip"
            _download_direct_url(url=direct_url, bearer_token=direct_token, dest_path=zip_file)
            count = _safe_extract_zip(zip_file, repo_root)
            print(f"[bootstrap] Extracted {count} files into {repo_root}")
    else:
        print(
            "[bootstrap] WARNING: No GITHUB_DATA_REPO+GITHUB_TOKEN or DATA_BUNDLE_URL configured; "
            "skipping remote download.",
            file=sys.stderr,
        )

    if not db_path.is_file() and (dataset_dir / "data" / "revenue_assurance.sqlite").is_file():
        print("[bootstrap] Building reconciliation.sqlite via backend CLI...")
        subprocess.run(
            [sys.executable, "-m", "app.cli", "run"],
            cwd=str(repo_root / "backend"),
            check=True,
        )

    if not db_path.is_file():
        print(
            f"[bootstrap] WARNING: {db_path} is still missing — Backend API will return HTTP 503 until data is provided.",
            file=sys.stderr,
        )
    else:
        print(f"[bootstrap] Ready: {db_path} ({db_path.stat().st_size} bytes)")


if __name__ == "__main__":
    bootstrap()
