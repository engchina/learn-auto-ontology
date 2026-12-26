"""Markdown の原稿と実機のスクリーンショットから B5 判の PDF を作る。

    uv run --with markdown --with playwright python tools/publish.py

必要なもの: Python パッケージ markdown と playwright、Chrome（BOOK_CHROMIUM で指定可）、
Noto Sans/Serif CJK JP と Noto Color Emoji フォント。
生成物: book/learn-auto-ontology-ja.pdf
組版の仕組みは learn-databricks の tools/publish.py と同じ。
"""
import html
import os
import re
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"
PARTS = [("Auto Ontology をはじめる", "01-basics"), ("オントロジーを作る", "02-ontology"),
         ("質問して答えを得る", "03-answer"), ("育てて、つなぐ", "04-operate")]
TITLE = "人事データで学ぶ NVIDIA Auto Ontology"
PART_NOTES = [
    "手元で Auto Ontology を起動し、画面の構成と、接続先から取り込んだカタログを確かめます。",
    "セマンティックコンパイルでオントロジーを作り、できた用語とつながりを読みます。第 8 章と第 9 章では、その裏で動くコードとプロンプトを読みます。",
    "チャットで質問し、答えがどう作られるかを見ます。第 11 章と第 12 章では、エージェントのプロンプトと答えを検査するコードを読みます。",
    "人が直して認定し、分析を登録し、API と MCP で外のツールにつなぎます。",
]
NAV = re.compile(r"^\[[^\n]*(?:目次|前の章|次の章|付録 A →|第 16 章)[^\n]*$\n?", re.M)


def render(text):
    return markdown.markdown(text, extensions=["fenced_code", "tables"])


def sheet(body, header, chapter="", style="", anchor=""):
    return (f'<section class="sheet {style}" data-chapter="{chapter}" id="{anchor}">'
            f'<div class="running">{header}</div><main>{body}</main>'
            f'<footer><span>{TITLE}</span><b></b></footer></section>')


def chapter_files():
    return [p for _, d in PARTS for p in sorted((ROOT / "course" / d).glob("ch*.md"))]


def unlink(text):
    """本の中では開けない相対リンクを文字にする。"""
    return re.sub(r"\[([^\]]+)\]\((?!file:|https?:)[^)]*\)", r"\1", text)


def clean(text):
    """PDF 用に原稿を整える: 章題とナビを外し、相対リンクを文字にする。図注は原稿に書いてある。"""
    text = text.split("\n", 1)[1]
    text = NAV.sub("", text)
    text = text.replace("../../images/", (ROOT / "images").as_uri() + "/")
    return unlink(text)


def manuscript():
    sheets = ['<section class="sheet cover"><span>NVIDIA Auto Ontology　／　日本語ハンズオン</span>'
              '<div class="rule"></div><h1>人事データで学ぶ<br>NVIDIA<br>Auto Ontology</h1>'
              '<p>オントロジーを作り、答え、育てる</p>'
              '<div class="imprint">Oracle HR スキーマで学ぶ　全 16 章＋付録<br>'
              '実機の画面とプロンプト・コードで読む</div></section>']
    readme = (ROOT / "README.md").read_text()
    for name in ["はじめに", "本書の使い方", "本書の環境を作る"]:
        body = readme.split(f"## {name}")[1].split("\n## ")[0]
        sheets.append(sheet(f"<h1>{name}</h1>" + render(unlink(NAV.sub("", body))), "はじめに"))
    chapters = chapter_files()
    titles = [p.read_text().splitlines()[0].split("　", 1)[1] for p in chapters]
    toc, start = "", 0
    for part, (name, _) in enumerate(PARTS):
        count = len(sorted((ROOT / "course" / PARTS[part][1]).glob("ch*.md")))
        toc += f'<h2>第 {part + 1} 部　{name}</h2>'
        for i in range(start, start + count):
            toc += (f'<a href="#ch{i+1}"><b>{i+1:02}</b><span>{html.escape(titles[i])}</span>'
                    '<small></small></a>')
        start += count
    toc += '<h2>付録</h2><a href="#appA"><b>A</b><span>本書の環境と、日本語化のために加えた変更</span><small></small></a>'
    sheets.append(sheet('<div class="eyebrow">目次</div>' + toc, "目次", style="toc"))
    part_of = [i for i, (_, d) in enumerate(PARTS) for _ in (ROOT / "course" / d).glob("ch*.md")]
    for n, path in enumerate(chapters, 1):
        if n == 1 or part_of[n-1] != part_of[n-2]:
            k = part_of[n-1]
            sheets.append(f'<section class="sheet part"><div class="eyebrow">第 {k + 1} 部</div>'
                          f'<h1>{PARTS[k][0]}</h1><p>{PART_NOTES[k]}</p></section>')
        sections = re.split(r"\n(?=## )", clean(path.read_text()).strip())
        header = f"第 {n} 章　{titles[n-1]}"
        first = (f'<div class="eyebrow">第 {part_of[n-1] + 1} 部　{PARTS[part_of[n-1]][0]}　／　第 {n} 章</div>'
                 f'<h1>{titles[n-1]}</h1>')
        for j, section in enumerate(sections):
            body = (first if j == 0 else "") + render(section)
            sheets.append(sheet(body, header, str(n), anchor=f"ch{n}" if j == 0 else ""))
    appendix = ROOT / "course/appendix/a-environment.md"
    title = appendix.read_text().splitlines()[0].split("　", 1)[1]
    for j, section in enumerate(re.split(r"\n(?=## )", clean(appendix.read_text()).strip())):
        body = (f'<div class="eyebrow">付録 A</div><h1>{title}</h1>' if j == 0 else "") + render(section)
        sheets.append(sheet(body, f"付録 A　{title}", "appendix", anchor="appA" if j == 0 else ""))
    return "".join(sheets)


LAYOUT_JS = """async () => {
  function fits(p) {
    return p.querySelector('main').getBoundingClientRect().bottom + 10 <
           p.querySelector('footer').getBoundingClientRect().top;
  }
  // 一つの節がページに収まらなければ、段落単位で次のページへ送る。図と図注は離さない
  for (const p of [...document.querySelectorAll('.sheet[data-chapter]')]) {
    if (fits(p)) continue;
    const blocks = [...p.querySelector('main').children];
    const insertBefore = p.nextSibling;
    p.querySelector('main').replaceChildren();
    let current = p;
    for (let i = 0; i < blocks.length; i++) {
      const group = document.createElement('div');
      group.append(blocks[i]);
      if (blocks[i].querySelector && blocks[i].querySelector('img') && blocks[i+1]?.querySelector?.('em')) group.append(blocks[++i]);
      // 見出しだけがページの最後に残らないよう、次の要素と組にする
      if (/^H[23]$/.test(blocks[i].tagName) && blocks[i+1]) group.append(blocks[++i]);
      current.querySelector('main').append(group);
      if (!fits(current)) {
        group.remove();
        const extra = p.cloneNode(true);
        extra.removeAttribute('id');
        extra.querySelector('main').replaceChildren(group);
        p.parentNode.insertBefore(extra, insertBefore);
        current = extra;
      }
    }
  }
  // 同じ章の短いページは前のページに詰める
  for (const p of [...document.querySelectorAll('.sheet[data-chapter]')]) {
    if (!p.isConnected || !p.dataset.chapter) continue;
    let next = p.nextElementSibling;
    while (next && next.dataset.chapter === p.dataset.chapter) {
      const content = next.querySelector('main');
      const group = document.createElement('div');
      group.append(...content.children);
      p.querySelector('main').append(group);
      if (!fits(p)) { content.append(...group.children); group.remove(); break; }
      next.remove();
      next = p.nextElementSibling;
    }
  }
  await Promise.all([...document.images].map(im => im.decode().catch(() => null)));
  const pages = [...document.querySelectorAll('.sheet')];
  const problems = [];
  for (const [i, p] of pages.entries()) {
    if (!p.querySelector('footer')) continue;
    if (!fits(p)) problems.push('ページの高さを超えています: ' + (i+1) + ' ' + p.innerText.slice(0,65));
    if ([...p.querySelectorAll('img')].some(im => !im.naturalWidth)) problems.push('図版がありません: ' + (i+1));
    for (const pre of p.querySelectorAll('pre')) if (pre.scrollWidth > pre.clientWidth + 1) problems.push('コードがはみ出しています: ' + (i+1));
    for (const t of p.querySelectorAll('table')) if (t.getBoundingClientRect().right > p.querySelector('main').getBoundingClientRect().right + 1) problems.push('表がはみ出しています: ' + (i+1));
    p.querySelector('footer b').textContent = i+1;
  }
  for (const link of document.querySelectorAll('.toc a')) {
    link.querySelector('small').textContent = pages.indexOf(document.querySelector(link.hash))+1;
  }
  return problems;
}"""


def main():
    out = ROOT / ".build"
    out.mkdir(exist_ok=True)
    proof = out / "proof.html"
    proof.write_text('<!doctype html><html lang="ja"><meta charset="utf-8">'
                     f'<title>{TITLE}</title>'
                     + '<style>' + (BOOK / "print.css").read_text() + '</style>' + manuscript())
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=os.environ.get("BOOK_CHROMIUM", "/usr/bin/google-chrome"))
        page = browser.new_page()
        page.goto(proof.as_uri())
        page.evaluate("document.fonts.ready")
        problems = page.evaluate(LAYOUT_JS)
        if problems:
            raise SystemExit("\n".join(problems))
        page.pdf(path=BOOK / "learn-auto-ontology-ja.pdf", print_background=True,
                 prefer_css_page_size=True, outline=True, tagged=True)
        browser.close()


if __name__ == "__main__":
    main()
