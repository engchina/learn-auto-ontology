"""実際に動いている Auto Ontology（http://localhost:3100）の画面を撮り、ハイライトを描く。

usage:
  AO_EMAIL=admin@local.dev AO_PASSWORD=... uv run --with playwright python tools/shoot.py ch03 [ch04 ...]

- 撮影の手順は tools/chapters.py に章ごとの関数として書いてある。
- ログイン状態は AO_STATE（既定: /tmp/ao-state.json）に保存して使い回す。パスワードはリポジトリに置かない。
- 生の画像は raw/（.gitignore 済み）、ハイライト済みの画像は images/chNN/ に出力する。
"""

import os
import sys
from pathlib import Path

from playwright.sync_api import Locator, Page, sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from annotate import render  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get("AO_URL", "http://localhost:3100")
STATE = Path(os.environ.get("AO_STATE", "/tmp/ao-state.json"))
CHROME = os.environ.get("AO_CHROME", "/usr/bin/google-chrome")
VW, VH = 1280, 800
DPR = 2  # B5 判（本文幅 148mm）で 300dpi 以上：幅 900 CSS px の切り出し → 1800px


class Shooter:
    def __init__(self, page: Page, chapter: str):
        self.page = page
        self.ch = chapter

    def go(self, path: str, wait: str | None = None, settle: int = 1500) -> None:
        self.page.goto(BASE + path, wait_until="domcontentloaded")
        if wait:
            self.page.get_by_text(wait, exact=False).first.wait_for(timeout=60000)
        self.page.wait_for_timeout(settle)

    def t(self, text: str, nth: int = 0, exact: bool = True) -> Locator:
        return self.page.get_by_text(text, exact=exact).filter(visible=True).nth(nth)

    def css(self, sel: str, nth: int = 0) -> Locator:
        return self.page.locator(sel).nth(nth)

    def box(self, loc: Locator, up: int = 0) -> list[float]:
        for _ in range(up):
            loc = loc.locator("xpath=..")
        b = loc.bounding_box(timeout=15000)
        if b is None:
            raise RuntimeError(f"not visible: {loc}")
        return [b["x"], b["y"], b["width"], b["height"]]

    def around(self, *items, pad: float = 16, minw: float = 0) -> list[float]:
        """要素（Locator か [x,y,w,h]）をすべて含む切り出し範囲。minw に満たなければ左右に広げる。"""
        rects = [self.box(i) if isinstance(i, Locator) else i for i in items]
        x0 = min(r[0] for r in rects) - pad
        y0 = min(r[1] for r in rects) - pad
        x1 = max(r[0] + r[2] for r in rects) + pad
        y1 = max(r[1] + r[3] for r in rects) + pad
        if x1 - x0 < minw:
            grow = (minw - (x1 - x0)) / 2
            x0, x1 = x0 - grow, x1 + grow
        return [round(max(0, x0)), round(max(0, y0)), round(min(VW, x1) - max(0, x0)),
                round(min(VH, y1) - max(0, y0))]

    def shot(self, name: str, marks: list[dict] | None = None, crop=None, dim: bool = True,
             full: bool = False) -> str:
        """marks: [{"loc": Locator | [x,y,w,h], "n": 1, "label": "...", "side": "right", "up": 0}]"""
        raw = ROOT / "raw" / self.ch / f"{name}.png"
        raw.parent.mkdir(parents=True, exist_ok=True)
        out_marks = []
        for m in marks or []:
            loc = m.pop("loc")
            if isinstance(loc, Locator):
                for _ in range(m.pop("up", 0)):
                    loc = loc.locator("xpath=..")
                try:
                    b = loc.bounding_box(timeout=8000)
                except Exception as e:
                    raise RuntimeError(f"{name}: mark {m} not found ({loc})") from e
                if b is None:
                    raise RuntimeError(f"{name}: element not visible for mark {m}")
                rect = [round(b["x"]), round(b["y"]), round(b["width"]), round(b["height"])]
            else:
                rect = loc
            out_marks.append({**m, "rect": rect})
        self.page.mouse.move(VW - 5, VH - 5)  # ホバー表示を消す
        self.page.screenshot(path=str(raw), full_page=full)
        out = ROOT / "images" / self.ch / f"{name}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        spec = {"src": str(raw), "out": str(out), "vw": VW, "dim": dim and bool(out_marks),
                "marks": out_marks}
        if crop is not None:
            if isinstance(crop, Locator):
                b = crop.bounding_box()
                crop = [b["x"], b["y"], b["width"], b["height"]]
            x, y, w, h = crop
            x, y = max(0, x), max(0, y)
            spec["crop"] = [x, y, min(w, VW - x), min(h, VH - y)]
        render(spec)
        print("wrote", out.relative_to(ROOT))
        return str(out)


def login(page: Page) -> None:
    page.goto(BASE + "/login", wait_until="domcontentloaded")
    page.locator("input[type=email], input[name=email]").first.fill(os.environ["AO_EMAIL"])
    page.locator("input[type=password]").first.fill(os.environ["AO_PASSWORD"])
    page.locator("button[type=submit]").first.click()
    page.wait_for_url(lambda u: "/login" not in u, timeout=60000)


def main(chapters: list[str]) -> None:
    import chapters as book

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--lang=ja-JP", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        ctx_args = {"viewport": {"width": VW, "height": VH}, "locale": "ja-JP",
                    "device_scale_factor": DPR}
        if STATE.exists():
            ctx_args["storage_state"] = str(STATE)
        ctx = browser.new_context(**ctx_args)
        page = ctx.new_page()
        page.goto(BASE + "/chat", wait_until="domcontentloaded")
        page.wait_for_timeout(1500)
        if "/login" in page.url:
            login(page)
            ctx.storage_state(path=str(STATE))
        for ch in chapters:
            try:
                getattr(book, ch)(Shooter(page, ch))
            except Exception as e:  # 1 章の失敗で残りの章を止めない
                print(f"FAILED {ch}: {str(e).splitlines()[0]}")
        ctx.storage_state(path=str(STATE))
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
