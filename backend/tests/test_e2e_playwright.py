"""End-to-end Playwright browser tests for BriefReady."""

import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

import pytest
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"
SCREENSHOT_DIR = ROOT_DIR / "docs" / "screenshots"

BACKEND_PORT = 18000
FRONTEND_PORT = 15173
APP_URL = f"http://127.0.0.1:{FRONTEND_PORT}"


def _wait_for_url(url: str, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.4)
    raise RuntimeError(f"Server did not become ready at {url} within {timeout}s")


@pytest.fixture(scope="module")
def live_servers():
    """Start isolated FastAPI + Vite dev servers for E2E verification."""
    env_backend = os.environ.copy()
    env_backend["CORS_ORIGINS"] = APP_URL
    env_backend["NVIDIA_DEMO_MODE"] = "true"

    backend_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(BACKEND_PORT),
        ],
        cwd=str(BACKEND_DIR),
        env=env_backend,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    env_frontend = os.environ.copy()
    env_frontend["VITE_PROXY_TARGET"] = f"http://127.0.0.1:{BACKEND_PORT}"

    frontend_proc = subprocess.Popen(
        [
            "cmd.exe",
            "/c",
            f"npm run dev -- --host 127.0.0.1 --port {FRONTEND_PORT} --bypass-lock",
        ],
        cwd=str(FRONTEND_DIR),
        env=env_frontend,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        _wait_for_url(f"http://127.0.0.1:{BACKEND_PORT}/api/health", timeout=20.0)
        _wait_for_url(APP_URL, timeout=20.0)
        yield APP_URL
    finally:
        backend_proc.terminate()
        try:
            backend_proc.wait(timeout=5)
        except Exception:
            backend_proc.kill()

        subprocess.run(
            ["taskkill", "/PID", str(frontend_proc.pid), "/T", "/F"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )


def _launch_browser(p):
    """Launch cached Chromium or fallback to system Edge headless."""
    try:
        return p.chromium.launch(headless=True)
    except Exception:
        local_pw = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
        if local_pw.exists():
            for candidate in sorted(local_pw.glob("chromium-*/chrome-win*/chrome.exe"), reverse=True):
                return p.chromium.launch(executable_path=str(candidate), headless=True)
        return p.chromium.launch(channel="msedge", headless=True)


def test_full_e2e_workflow_and_screenshots(live_servers):
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = _launch_browser(p)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            permissions=["clipboard-read", "clipboard-write"],
        )
        page = context.new_page()

        # 1. Landing page & empty validation
        page.goto(live_servers, wait_until="networkidle")
        assert page.get_by_text("Don't let AI guess your project scope.").is_visible()
        assert page.get_by_text("Sample Mode").first.is_visible()
        page.screenshot(path=str(SCREENSHOT_DIR / "01-landing-page.png"), full_page=True)

        page.get_by_role("button", name="Analyse Request").click()
        assert page.get_by_role("alert").get_by_text("Please enter a project request.").is_visible()

        # 2. About & Privacy modal
        page.get_by_role("button", name="About & Privacy", exact=True).click()
        assert page.get_by_role("dialog").is_visible()
        assert page.get_by_text("No database persistence:").is_visible()
        page.screenshot(path=str(SCREENSHOT_DIR / "02-about-privacy.png"))
        page.get_by_role("button", name="Close", exact=True).click()
        assert not page.get_by_role("dialog").is_visible()

        # 3. Load clothing e-commerce demo scenario and analyze
        page.get_by_role("button", name="Use example", exact=True).click()
        textarea = page.locator("#project-request-input")
        assert "clothing brand" in textarea.input_value()

        page.get_by_role("button", name="Analyse Request").click()
        page.get_by_role("heading", name="Analysis Results").wait_for(timeout=10000)

        # Verify Demo Scenario assertions
        assert page.get_by_text("Sample Mode:").is_visible()
        assert page.get_by_text("E-commerce website", exact=True).first.is_visible()
        assert page.get_by_text("Client business domain: clothing brand", exact=True).is_visible()
        assert page.get_by_text("I will provide the product images", exact=True).is_visible()
        assert page.get_by_text("modern", exact=True).first.is_visible()
        assert page.get_by_text("quickly", exact=True).first.is_visible()
        assert page.get_by_text("Payment methods and checkout gateway requirements are not specified.", exact=True).is_visible()

        page.screenshot(path=str(SCREENSHOT_DIR / "03-analysis-desktop.png"), full_page=True)

        # 4. Inline brief editing & copy button feedback
        page.get_by_role("button", name="Edit", exact=True).click()
        brief_editor = page.get_by_label("Edit project brief")
        brief_editor.fill("Updated Brief: E-commerce website for clothing brand — Payment & deadline To be confirmed.")
        page.get_by_role("button", name="Save", exact=True).click()
        assert page.get_by_text("Updated Brief: E-commerce website for clothing brand", exact=False).is_visible()

        page.get_by_role("button", name="Copy Brief").click()
        page.get_by_text("Copied").first.wait_for(timeout=3000)
        assert page.get_by_text("Copied").first.is_visible()

        # 5. Tabs & checklist toggle & regenerate questions
        page.get_by_role("tab", name="Confirmed").click()
        assert page.get_by_text("E-commerce website", exact=True).first.is_visible()
        page.get_by_role("tab", name="All Sections").click()

        page.get_by_role("button", name="Regenerate").click()
        first_checkbox = page.locator('input[type="checkbox"]').first
        was_checked = first_checkbox.is_checked()
        first_checkbox.click()
        assert first_checkbox.is_checked() != was_checked

        # 6. Mobile responsive check (390x844)
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(200)
        overflow = page.evaluate(
            "document.documentElement.scrollWidth > document.documentElement.clientWidth"
        )
        assert not overflow, "Mobile layout has horizontal overflow"
        page.screenshot(path=str(SCREENSHOT_DIR / "04-analysis-mobile.png"), full_page=True)

        # 7. Reset / New Analysis
        page.get_by_role("button", name="New Analysis").first.click()
        assert page.locator("#project-request-input").is_visible()
        assert page.locator("#project-request-input").input_value() == ""

        browser.close()
