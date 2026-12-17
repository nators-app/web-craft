"""시안 폴더 찌꺼기 정리 — 최종 전달용 파일만 남기고 나머지를 _trash 의 버전별 폴더로 옮긴다. 지우지 않는다.

쓰는 법:
  python 정리.py <시안 폴더>              → 옮길 목록만 보여 줌 (아무것도 안 옮김)
  python 정리.py <시안 폴더> --apply      → 실제로 옮김
  python 정리.py <시안 폴더> --apply --keep "참고\\로고.svg" --keep "메모.md"   → 더 남길 것 지정
"""
import sys, re, shutil, pathlib, datetime, argparse

# 최종으로 AI에게 보낼 때 쓰는 파일 (시안 폴더 기준 상대 경로)
KEEP_FILES = {
    "시안.html", "제작사양서.md", "작업지시서.md", "분석 노트.md", "구성표.txt",
    "조립 도구.html", "검수/검수표.md", "보안/보안 점검표.md",
}
KEEP_DIRS = {"조립도구/src", "검수/화면"}             # 안의 파일 전부 남김
KEEP_IN_TOOL = {"조립도구/Cargo.toml", "조립도구/Cargo.lock", "조립도구/구성.txt"}
TRASH = "_trash"

VER_PATTERNS = [
    (re.compile(r"(?i)(?:^|[ _\-(])v[_.]?(\d+(?:\.\d+)*)"), lambda m: "v" + m.group(1)),
    (re.compile(r"(\d+)\s*판"), lambda m: m.group(1) + "판"),
    (re.compile(r"\((\d+)\)"), lambda m: "사본" + m.group(1)),
    (re.compile(r"(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})"), lambda m: f"{m.group(1)}-{m.group(2)}-{m.group(3)}"),
    (re.compile(r"(?i)(old|이전|백업|backup|임시|tmp|temp|draft|초안)"), lambda m: "이전판"),
]


def version_of(p: pathlib.Path, rel: str) -> str:
    if rel.startswith("조립도구/target/"):
        return "빌드 찌꺼기(다시 지으면 생김)"
    for pat, name in VER_PATTERNS:
        m = pat.search(p.stem)
        if m:
            return name(m)
    t = datetime.datetime.fromtimestamp(p.stat().st_mtime)
    return t.strftime("%Y-%m-%d_%H시")


def keep(rel: str, extra: set) -> bool:
    if rel in KEEP_FILES or rel in KEEP_IN_TOOL or rel in extra:
        return True
    return any(rel.startswith(d + "/") for d in KEEP_DIRS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--apply", action="store_true"); ap.add_argument("--keep", action="append", default=[])
    a = ap.parse_args()
    root = pathlib.Path(a.folder).resolve()
    if not (root / "조립 도구.html").exists() and not (root / "조립도구" / "Cargo.toml").exists():
        print("이 폴더에 조립도구가 없습니다 — 시안 폴더([#NN]_…)를 골라 주세요."); return 2
    extra = {k.replace("\\", "/") for k in a.keep}
    plan = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if rel.startswith(TRASH + "/") or keep(rel, extra):
            continue
        plan.append((rel, version_of(p, rel), p.stat().st_size))
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    lines = [f"# 찌꺼기 정리 — {stamp}", "", f"- 시안 폴더: {root}", f"- 남긴 것: 최종 전달용 파일 ({', '.join(sorted(KEEP_FILES))} · 조립도구 원본)",
             f"- 옮긴 곳: {TRASH}\\{stamp}\\<버전>\\원래 자리", "- 지우지 않았습니다. 지우는 것은 작가님이 하십니다.", "",
             "| 버전 | 원래 자리 | 크기 |", "|---|---|---|"]
    for rel, ver, size in plan:
        lines.append(f"| {ver} | {rel} | {size:,} B |")
    if not plan:
        lines.append("| — | 옮길 것 없음 | — |")
    report = "\n".join(lines)
    if not a.apply:
        print("(미리보기 — 아직 아무것도 옮기지 않았습니다)\n" + report); return 0
    if not plan:
        print(report); return 0
    base = root / TRASH / stamp
    for rel, ver, _ in plan:
        dst = base / ver / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(root / rel), str(dst))
    for d in sorted({(root / rel).parent for rel, _, _ in plan}, key=lambda x: -len(x.parts)):
        try:
            if d != root and not any(d.iterdir()): d.rmdir()   # 비게 된 폴더만 정리 (파일은 지우지 않음)
        except OSError:
            pass
    (base / "옮긴 목록.md").write_text(report, encoding="utf-8")
    idx = root / TRASH / "_목록.md"
    head = "" if idx.exists() else "# _trash 목록\n\n정리할 때마다 한 줄씩. 지우는 것은 작가님이 하십니다.\n\n"
    with idx.open("a", encoding="utf-8") as f:
        f.write(head + f"- {stamp} — {len(plan)}개 옮김 ({', '.join(sorted({v for _, v, _ in plan}))}) → {stamp}\\옮긴 목록.md\n")
    print(report); return 0


if __name__ == "__main__":
    sys.exit(main())
