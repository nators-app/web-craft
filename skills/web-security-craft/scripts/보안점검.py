"""우리 시안 폴더 보안 점검 — 비밀값 유출과 시안 페이지의 흔한 허점을 찾는다 (읽기만 함).

쓰는 법:
  python 보안점검.py <점검할 폴더> [<결과 폴더>]
결과: <결과 폴더>\보안 점검표.md  (값은 앞 4글자만 보이고 나머지는 가림)
이 스크립트는 우리 폴더의 파일만 읽는다. 바깥 사이트에 접속하거나 무엇을 보내지 않는다.
"""
import sys, re, pathlib, datetime, fnmatch

SECRET_RULES = [
    ("AWS 열쇠", r"AKIA[0-9A-Z]{16}"),
    ("구글 API 열쇠", r"AIza[0-9A-Za-z\-_]{35}"),
    ("GitHub 토큰", r"gh[pousr]_[0-9A-Za-z]{36,}"),
    ("Slack 토큰", r"xox[abprs]-[0-9A-Za-z-]{10,}"),
    ("OpenAI·Anthropic 계열 열쇠", r"sk-(?:ant-)?[0-9A-Za-z\-_]{20,}"),
    ("Cloudflare 토큰 후보", r"(?i)cloudflare[^\n]{0,40}['\"=: ]([0-9A-Za-z_\-]{37,40})"),
    ("개인 열쇠 파일 내용", r"-----BEGIN (?:RSA |EC |OPENSSH |)PRIVATE KEY-----"),
    ("비밀번호 적힘", r"(?i)(password|passwd|pwd|비밀번호)\s*[:=]\s*['\"]?[^\s'\"<>]{4,}"),
    ("열쇠 · 토큰 적힘", r"(?i)(api[_-]?key|secret|token|access[_-]?key)\s*[:=]\s*['\"]?[0-9A-Za-z\-_\.]{12,}"),
    ("주소에 계정 · 비밀번호", r"[a-z]+://[^/\s:@]+:[^/\s@]+@"),
]
MUST_IGNORE = [".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "credentials*.json", "secrets*", "*.sqlite", "*.log", "target/", "node_modules/", "구성.txt"]
SKIP_DIRS = {".git", "target", "node_modules", "화면"}
TEXT_EXT = {".html", ".htm", ".css", ".js", ".json", ".md", ".txt", ".rs", ".toml", ".env", ".yml", ".yaml", ".ini", ".cfg", ".py", ".ps1", ".bat", ".sh", ""}


def mask(v):
    v = v.strip()
    return v[:4] + "…" + f"({len(v)}자)" if len(v) > 4 else "…"


def gitignore_rules(root):
    g = root / ".gitignore"
    if not g.exists():
        return None
    return [l.strip() for l in g.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip() and not l.startswith("#")]


def ignored(rel, rules):
    rel = rel.replace("\\", "/")
    for r in rules or []:
        r2 = r.rstrip("/")
        if fnmatch.fnmatch(rel, r2) or fnmatch.fnmatch(rel.split("/")[-1], r2) or rel.startswith(r2 + "/") or ("/" + r2 + "/") in ("/" + rel + "/"):
            return True
    return False


def page_checks(text):
    out = []
    if re.search(r"(?:src|href)=[\"']http://", text): out.append(("높음", "보안 연결이 아닌 http:// 자원을 불러옴 (.app 도메인에서는 막힘)"))
    for m in re.finditer(r"<a [^>]*target=[\"']_blank[\"'][^>]*>", text):
        if "noopener" not in m.group(0): out.append(("중간", "새 창 링크에 rel=\"noopener noreferrer\" 없음")); break
    if "<script" in text and "Content-Security-Policy" not in text: out.append(("중간", "스크립트가 있는데 내용 보안 정책(CSP)이 없음 — 배포할 때 머리말이나 meta로 넣기"))
    if re.search(r"<iframe(?![^>]*sandbox)", text): out.append(("중간", "iframe에 sandbox가 없음"))
    if re.search(r"\.innerHTML\s*=|document\.write\(|eval\(|new Function\(", text): out.append(("중간", "글을 그대로 HTML로 꽂는 코드(innerHTML · document.write · eval) — 바깥에서 온 글이 들어가면 위험"))
    if re.search(r"<form[^>]*method=[\"']?get", text, re.I) and re.search(r"password", text, re.I): out.append(("높음", "비밀번호를 GET 폼으로 보냄"))
    if re.search(r"https?://[^\"'\s]*\?(?:[^\"'\s]*&)?(?:key|token|apikey)=", text, re.I): out.append(("높음", "주소에 열쇠 · 토큰이 붙어 있음"))
    return out


def main(target, outdir=None):
    root = pathlib.Path(target).resolve()
    out = pathlib.Path(outdir).resolve() if outdir else root
    out.mkdir(parents=True, exist_ok=True)
    rules = gitignore_rules(root)
    secrets, risky_files, pages = [], [], []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts[:-1]) or not p.is_file():
            continue
        rel = str(p.relative_to(root))
        name = p.name
        if any(fnmatch.fnmatch(name, pat) for pat in MUST_IGNORE if not pat.endswith("/")):
            risky_files.append((rel, "숨김 목록에 있음" if ignored(rel, rules) else "숨김 목록에 없음 — 올리면 유출"))
        if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > 3_000_000:
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for label, pat in SECRET_RULES:
            for m in re.finditer(pat, text):
                line = text.count("\n", 0, m.start()) + 1
                secrets.append((rel, line, label, mask(m.group(m.lastindex or 0)), ignored(rel, rules)))
        if p.suffix.lower() in (".html", ".htm"):
            for sev, msg in page_checks(text):
                pages.append((rel, sev, msg))
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    md = ["# 보안 점검표", "", f"- 점검한 때: {now}", f"- 점검한 곳: {root}",
          f"- 숨김 목록(.gitignore): {'있음 · ' + str(len(rules)) + '줄' if rules is not None else '없음'}", ""]
    md += ["## 1. 비밀값 유출", ""]
    if secrets:
        md += ["| 파일 | 줄 | 무엇 | 값(가림) | 숨김 목록 |", "|---|---|---|---|---|"]
        md += [f"| {r} | {l} | {k} | {v} | {'있음' if ig else '없음'} |" for r, l, k, v, ig in secrets]
    else:
        md += ["- 찾은 것 없음"]
    md += ["", "## 2. 올리면 안 되는 파일", ""]
    md += [f"- {r} — {s}" for r, s in risky_files] or ["- 없음"]
    if rules is None:
        md += ["- 이 폴더에 .gitignore 가 없음 — 저장소로 올릴 계획이면 먼저 만들 것 (검증 요청 뒤)"]
    else:
        missing = [m for m in MUST_IGNORE if not any(m.rstrip("/") == r.rstrip("/") for r in rules)]
        if missing: md += [f"- 숨김 목록에 없는 기본 항목: {', '.join(missing)}"]
    md += ["", "## 3. 시안 페이지의 허점", ""]
    if pages:
        md += ["| 파일 | 무게 | 내용 |", "|---|---|---|"] + [f"| {r} | {s} | {m} |" for r, s, m in pages]
    else:
        md += ["- 찾은 것 없음"]
    md += ["", "값은 앞 4글자만 적었다. 진짜 열쇠가 나왔으면 그 열쇠는 이미 샌 것으로 보고 발급처에서 바꾸는(폐기 · 재발급) 것이 먼저다."]
    (out / "보안 점검표.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    return 1 if secrets or any(s == "높음" for _, s, _ in pages) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
