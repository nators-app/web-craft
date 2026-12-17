"""세 기기 화면 검수 — 시안 HTML 하나를 여러 화면 폭으로 열어 보고 검수표를 만든다.

쓰는 법:
  python 검수.py <시안.html 또는 http 주소> <결과 폴더>
필요: pip install playwright  →  python -m playwright install chromium
      (이미 깔린 크롬을 쓰려면 환경 변수 CHROME_PATH 에 크롬 실행 파일 위치)
"""
import sys, os, pathlib, datetime
from playwright.sync_api import sync_playwright

# (이름, 폭, 높이, 기대하는 최대 단 수)
SIZES = [
    ("PC 넓은 화면", 1440, 900, 3),
    ("PC 노트북", 1280, 800, 3),
    ("PC 좁은 창", 1024, 768, 3),
    ("태블릿 세로", 834, 1112, 2),
    ("태블릿 작은 세로", 768, 1024, 2),
    ("폰 가로", 844, 390, 2),
    ("폰 세로", 390, 844, 1),
    ("작은 폰 세로", 360, 740, 1),
]

PROBE = r"""() => {
  const W = innerWidth, out = {};
  out.overflowX = document.documentElement.scrollWidth - W;
  const wide = [...document.querySelectorAll('body *')].filter(e => {
    const r = e.getBoundingClientRect(); if (!(r.width && r.right > W + 1) || getComputedStyle(e).position === 'fixed') return false;
    for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll') return false; }
    return true;
  });
  out.wideCount = wide.length;
  out.wideSample = wide.slice(0, 3).map(e => e.tagName.toLowerCase() + (e.className ? '.' + String(e.className).split(' ')[0] : ''));
  out.maxCols = Math.max(0, ...[...document.querySelectorAll('.cols')].map(e => {
    const s = getComputedStyle(e);
    if (s.display === 'grid') return s.gridTemplateColumns.split(' ').length;
    return parseInt(s.columnCount) || 1;
  }));
  const texts = [...document.querySelectorAll('p,li,a,span,button,h1,h2,h3,h4,summary')].filter(e => e.offsetParent && e.textContent.trim());
  out.minFont = Math.min(...texts.map(e => parseFloat(getComputedStyle(e).fontSize)));
  const taps = [...document.querySelectorAll('a,button,summary')].filter(e => e.offsetParent);
  const small = taps.filter(e => { const r = e.getBoundingClientRect(); return r.height < 40 && !e.closest('footer') && !e.closest('p'); });
  out.smallTaps = small.length;
  out.smallSample = small.slice(0, 3).map(e => e.textContent.trim().slice(0, 12));
  // 위에 붙는 띠의 두께 = 첫 header 의 높이 (닫힌 펼침 메뉴 속 목록은 재지 않는다)
  const bar = document.querySelector('header');
  const nav = bar || document.querySelector('nav');
  out.navHeight = nav ? Math.round(nav.getBoundingClientRect().height) : 0;
  const links = document.querySelector('.navlinks, header .menu'), m = document.querySelector('.mnav');
  out.menuReachable = !!((links && links.offsetParent) || (m && m.offsetParent));
  const h1 = document.querySelector('h1');
  out.h1Clipped = h1 ? h1.scrollWidth > h1.clientWidth + 1 : false;
  return out;
}"""


def main(target, outdir):
    out = pathlib.Path(outdir); (out / "화면").mkdir(parents=True, exist_ok=True)
    url = target if target.startswith("http") else pathlib.Path(target).resolve().as_uri()
    rows, fails = [], []
    with sync_playwright() as pw:
        kw = {"executable_path": os.environ["CHROME_PATH"]} if os.environ.get("CHROME_PATH") else {}
        b = pw.chromium.launch(**kw)
        for name, w, h, cols in SIZES:
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(url); pg.wait_for_timeout(700)
            r = pg.evaluate(PROBE)
            pg.screenshot(path=str(out / "화면" / f"{w}x{h}.png"), full_page=True)
            probs = []
            if r["overflowX"] > 0: probs.append(f"옆으로 {r['overflowX']}px 넘침 ({', '.join(r['wideSample'])})")
            if r["maxCols"] > cols: probs.append(f"단이 {r['maxCols']}개 — 이 폭은 {cols}단까지")
            if r["minFont"] < 12: probs.append(f"가장 작은 글자 {r['minFont']}px (12px 미만)")
            if r["smallTaps"]: probs.append(f"누르기 작은 것 {r['smallTaps']}개 ({', '.join(r['smallSample'])})")
            if not r["menuReachable"]: probs.append("메뉴에 닿을 길이 없음")
            if r["h1Clipped"]: probs.append("큰 제목이 잘림")
            if w <= 760 and r["navHeight"] > 140: probs.append(f"상단바가 {r['navHeight']}px로 너무 두꺼움")
            rows.append((name, w, h, cols, r, probs))
            if probs: fails.append(name)
            pg.close()
        b.close()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [f"# 세 기기 화면 검수표", "", f"- 검수한 때: {now}", f"- 대상: {target}",
          f"- 결과: {'통과' if not fails else '고칠 것 있음 — ' + ', '.join(fails)}", "",
          "| 화면 | 폭×높이 | 기대 단 | 실제 단 | 옆 넘침 | 가장 작은 글자 | 작은 누름 | 메뉴 | 판정 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for name, w, h, cols, r, probs in rows:
        md.append(f"| {name} | {w}×{h} | {cols} | {r['maxCols']} | {max(r['overflowX'],0)}px | {r['minFont']}px | {r['smallTaps']} | {'닿음' if r['menuReachable'] else '없음'} | {'통과' if not probs else '고칠 것'} |")
    md += ["", "## 고칠 것", ""]
    md += [f"- {name} ({w}×{h}): " + "; ".join(probs) for name, w, h, cols, r, probs in rows if probs] or ["- 없음"]
    md += ["", "화면 그림은 같은 폴더의 `화면\\` 에 폭×높이 이름으로 있습니다."]
    (out / "검수표.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
