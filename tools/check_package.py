#!/usr/bin/env python3
"""world-class-designer 维护检查（仅维护者使用，运行时不读取，安装时可整个删除 tools/）。

只用标准库。检查包的"自洽性"：引用没断、归属与路由完整、版本号只在一处、外部核验记录没过期。
自洽不等于设计判断成立；设计质量只能由真实作品与真实渲染证明（见 SKILL.md 第 10、11 节）。

用法：
  python3 tools/check_package.py                 # 全量检查，有 ERROR 时退出码为 1
  python3 tools/check_package.py --outline       # 输出每个二级章节的字符数（读取预算参考）
  python3 tools/check_package.py --cost          # 计算 SKILL.md 第 7 节每行「必要」列的读取成本
  python3 tools/check_package.py --stale 120     # 核验记录超过 120 天即警告（默认 180）
  python3 tools/check_package.py --today 2026-12-21   # 指定"今天"（便于复现）
"""
import argparse, datetime, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CN = "一二三四五六七八九十百"


def load():
    files = {}
    for p in ["SKILL.md", "README.md"] + sorted(
        os.path.relpath(x, ROOT) for x in glob.glob(os.path.join(ROOT, "references", "*.md"))
    ):
        with open(os.path.join(ROOT, p), encoding="utf-8") as f:
            files[p] = f.read()
    return files


def norm(h):
    h = re.sub(r"^[%s]+、\s*" % CN, "", h)
    h = re.sub(r"^\d+[\.\)、]\s*", "", h)
    return h.strip()


def parse_sections(text):
    """返回 [(level, title_raw, title_norm, start_line, end_line_exclusive, chars)]，代码块内的 # 不算标题。"""
    lines = text.split("\n")
    heads, fence = [], False
    for i, l in enumerate(lines):
        if l.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", l)
        if m:
            heads.append((len(m.group(1)), m.group(2).strip(), i))
    out = []
    for k, (lv, raw, i) in enumerate(heads):
        end = len(lines)
        for lv2, _, j in heads[k + 1:]:
            if lv2 <= lv:
                end = j
                break
        body = "\n".join(lines[i:end])
        out.append((lv, raw, norm(raw), i + 1, end, len(re.sub(r"\s", "", body))))
    return out


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


REF = re.compile(r"`(\d\d)`((?:「[^」]+」[、，和与及或＋+/ ]*)+)")


def iter_refs(text):
    for m in REF.finditer(text):
        for s in re.findall(r"「([^」]+)」", m.group(2)):
            yield m.group(1), s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", action="store_true")
    ap.add_argument("--cost", action="store_true")
    ap.add_argument("--stale", type=int, default=180)
    ap.add_argument("--today", default=None)
    a = ap.parse_args()
    today = datetime.date.fromisoformat(a.today) if a.today else datetime.date.today()

    files = load()
    secs = {f: parse_sections(t) for f, t in files.items()}
    num2f = {re.match(r"references/(\d\d)-", f).group(1): f for f in files if f.startswith("references/")}
    names = {f: {s[2] for s in v} for f, v in secs.items()}
    errors, warns = [], []

    if a.outline:
        for f in num2f.values():
            print(f"## {f}  共 {sum(s[5] for s in secs[f] if s[0] == 2)} 字符（不含空白）")
            for lv, raw, n, ln, end, ch in secs[f]:
                if lv >= 2:
                    print(f"{'  ' * (lv - 2)}{ch:>6}  L{ln:<4} {raw}")
        return 0

    # 1 frontmatter
    fm = frontmatter(files["SKILL.md"])
    if not fm:
        errors.append("SKILL.md 缺少 YAML frontmatter")
    else:
        nm = re.search(r"^name:\s*(\S+)", fm, re.M)
        if not nm or nm.group(1) != "world-class-designer":
            errors.append("frontmatter name 必须是 world-class-designer")
        d = re.search(r"description:\s*>-?\n(.*?)(?=\n\S)", fm, re.S)
        desc = re.sub(r"\s+", " ", d.group(1)).strip() if d else ""
        if not desc:
            errors.append("frontmatter 缺少 description")
        elif len(desc) > 1024:
            errors.append(f"description 长 {len(desc)} 字符，超过 1024 上限")
        elif len(desc) > 900:
            warns.append(f"description 长 {len(desc)} 字符，接近 1024 上限")
        if not re.search(r'version:\s*"\d+\.\d+\.\d+"', fm):
            errors.append("frontmatter 缺少 metadata.version")

    # 2 版本号只在 SKILL.md frontmatter
    for f, t in files.items():
        if f == "SKILL.md":
            body = t.split("\n---\n", 1)[-1]
        else:
            body = t
        for m in re.finditer(r"(?<![\d.])v?\d+\.\d+\.\d+(?![\d.])", body):
            ctx = body[max(0, m.start() - 12): m.end() + 6]
            if re.search(r"GB|第\s*5\.\d|条|标准|提交|历史|标签", ctx):
                continue
            if f in ("README.md", "SKILL.md") and re.search(r"版本|vX|v\d|自 \d|起|递增|重测", ctx):
                warns.append(f"{f}: 疑似写了版本号 “{m.group(0)}”（版本号只应在 frontmatter）：…{ctx.strip()}…")

    # 3 交叉引用
    total = 0
    for f, t in files.items():
        for n, s in iter_refs(t):
            total += 1
            tgt = num2f.get(n)
            if not tgt:
                errors.append(f"{f}: 引用了不存在的文件编号 `{n}`「{s}」")
            elif s not in names[tgt]:
                hit = [x for x in names[tgt] if s in x or x in s]
                errors.append(f"{f}: 断链 `{n}`「{s}」" + (f"（相近：{hit[0]}）" if hit else ""))
    # 同文件内的「…」引用无法区分普通引号，只统计不报错
    # 4 归属声明：每个二级章节都应出现在「本文件拥有」里
    for n, f in num2f.items():
        first = next((l for l in files[f].split("\n") if l.startswith("本文件拥有")), None)
        if not first:
            errors.append(f"{f}: 缺少「本文件拥有」首行")
            continue
        for lv, raw, nn, ln, end, ch in secs[f]:
            if lv == 2:
                toks = [x for x in re.split(r"[、：:（）()\s/，,与和及｜]+", nn) if len(x) >= 2]
                if nn not in first and not any(x in first for x in toks):
                    warns.append(f"{f}:L{ln} 二级章节「{nn}」未在「本文件拥有」中找到对应归属")

    # 5 路由覆盖：每个二级章节至少被 SKILL.md 第 7 节引用一次（含子节引用）
    sk = files["SKILL.md"]
    s7 = sk[sk.index("## 7."): sk.index("## 8.")]
    routed, last = set(), None
    for m in re.finditer(r"`(\d\d)`|「([^」]+)」", s7):
        if m.group(1):
            last = m.group(1)
        elif last:
            routed.add((last, m.group(2)))
    for n, f in num2f.items():
        all_secs = secs[f]
        for idx, (lv, raw, nn, ln, end, ch) in enumerate(all_secs):
            if lv != 2:
                continue
            kids = [s[2] for s in all_secs[idx + 1:] if s[3] < end and s[0] > 2]
            cands = {nn, *kids}
            if not any(k[0] == n and (k[1] in cands) for k in routed):
                warns.append(f"{f}:L{ln} 二级章节「{nn}」在第 7 节路由表中没有入口")

    # 6 核验记录：日期与「未对照原文」标记
    date_pat = re.compile(r"核验日\s*(\d{4})-(\d{2})-(\d{2})")
    for f, t in files.items():
        for m in date_pat.finditer(t):
            try:
                d0 = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                errors.append(f"{f}: 非法核验日期 {m.group(0)}")
                continue
            if d0 > today:
                errors.append(f"{f}: 核验日 {d0} 晚于今天 {today}")
            elif (today - d0).days > a.stale:
                warns.append(f"{f}: 核验日 {d0} 已过 {(today - d0).days} 天（> {a.stale}），外部标准/浏览器支持需复核")
        for m in re.finditer(r"未逐条[^。；]*|待核实|据报道|未在本次对照[^。；，]*", t):
            warns.append(f"{f}: 含未对照原文的外部事实标记「{m.group(0)[:30]}」，发布前应核验或明确降级")

    # 7 路由成本
    def size_of(n, title):
        f = num2f[n]
        for lv, raw, nn, ln, end, ch in secs[f]:
            if nn == title:
                return ch
        return None

    if a.cost:
        print("SKILL.md 第 7 节各行「必要」列的读取成本（字符，不含空白；含子节全文；含多个并列场景的行取全部加总=上限）\n")
        for row in s7.split("\n"):
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if len(cells) < 3 or cells[0] in ("任务", "---") or set(cells[0]) <= set("-"):
                continue
            last, seen, tot, parts = None, set(), 0, []
            for m in re.finditer(r"`(\d\d)`|「([^」]+)」", cells[1]):
                if m.group(1):
                    last = m.group(1)
                elif last and (last, m.group(2)) not in seen:
                    seen.add((last, m.group(2)))
                    sz = size_of(last, m.group(2))
                    if sz is None:
                        parts.append((m.group(2), "?"))
                    else:
                        parts.append((m.group(2), sz))
            # 若同时列出父章节与其子节，父章节只算子节
            titles = {p[0] for p in parts if p[1] != "?"}
            for n_, t_ in list(seen):
                f = num2f[n_]
                allsec = secs[f]
                for idx, s in enumerate(allsec):
                    if s[2] == t_:
                        kids = {x[2] for x in allsec[idx + 1:] if x[3] < s[4] and x[0] > s[0]}
                        if kids & titles:
                            parts = [p for p in parts if p[0] != t_]
            tot = sum(p[1] for p in parts if p[1] != "?")
            print(f"{tot:>6}  {cells[0][:34]}")
            for t_, sz in parts:
                print(f"          {sz!s:>6}  {t_}")
        return 0

    print(f"引用 {total} 条；章节 {sum(len(v) for v in secs.values())} 个")
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"\n{len(errors)} 个错误，{len(warns)} 个警告")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
