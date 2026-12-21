#!/usr/bin/env python3
"""world-class-designer 维护检查（仅维护者使用，运行时不读取，安装时可整个删除 tools/）。

只用标准库。检查包的"自洽性"：引用没断、归属与路由完整、版本号只在一处、外部核验记录没过期，
以及自称的数字（入口字数、路由成本、媒介数量、文件地图）有没有和实际漂移。
自洽不等于设计判断成立；设计质量只能由真实作品与真实渲染证明（见 SKILL.md 第 10、11 节）。

用法：
  python3 tools/check_package.py                 # 全量检查，有 ERROR 时退出码为 1
  python3 tools/check_package.py --outline       # 输出每个二级章节的字符数（读取预算参考）
  python3 tools/check_package.py --cost          # 计算 SKILL.md 第 7 节每行「必要」列的读取成本
  python3 tools/check_package.py --pending       # 列出全部“待复核”条目的位置（二手转述的外部事实）
  python3 tools/check_package.py --stale 120     # 核验记录超过 120 天即警告（默认 180）
  python3 tools/check_package.py --today 2026-12-21   # 指定"今天"（便于复现）
  python3 tools/check_package.py --tolerance 0.15     # 自称数字与实测的容差（默认 0.10）

已知局限：路由成本列的校验只确认"每个自称数字都能由该行列出的章节组合得出"（容差内），
章节组合很多时这是宽松检查，只能抓大幅漂移；精确值仍以 --cost 为准。
"""
import argparse, datetime, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CN = "一二三四五六七八九十百"
DIG = {c: i for i, c in enumerate("零一二三四五六七八九")}


def cn2int(s):
    """把 一…九十九 的中文数字转成整数；失败返回 None。"""
    if not s or any(c not in "零一二三四五六七八九十" for c in s):
        return None
    if "十" not in s:
        return DIG[s] if len(s) == 1 else None
    a, b = s.split("十", 1)
    tens = DIG[a] if a else 1
    return tens * 10 + (DIG[b] if b else 0)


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
SKREF = re.compile(r"`SKILL\.md`「([^」]+)」")


def iter_refs(text):
    for m in REF.finditer(text):
        for s in re.findall(r"「([^」]+)」", m.group(2)):
            yield m.group(1), s


def subset_sums(vals):
    sums = {0}
    for v in vals:
        sums |= {s + v for s in sums}
    sums.discard(0)
    return sums


def route_rows(s7, size_of):
    """解析第 7 节表格，返回 [(cells, parts)]，parts 为「必要」列引用章节及其字符数（已去掉父子重复）。"""
    rows = []
    for row in s7.split("\n"):
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("任务", "---") or set(cells[0]) <= set("-"):
            continue
        last, seen, parts = None, [], []
        for m in re.finditer(r"`(\d\d)`|「([^」]+)」", cells[1]):
            if m.group(1):
                last = m.group(1)
            elif last and (last, m.group(2)) not in seen:
                seen.append((last, m.group(2)))
                parts.append((last, m.group(2), size_of(last, m.group(2))))
        rows.append((cells, parts))
    return rows


def lint_md(text):
    """Markdown 语法自检：代码围栏成对、表格每行列数一致。返回 [(行号, 说明)]。"""
    probs, lines = [], text.split("\n")
    if sum(1 for l in lines if l.strip().startswith("```")) % 2:
        probs.append((0, "代码围栏 ``` 数量为奇数，存在未闭合的围栏"))
    fence, i = False, 0

    def cols(l):
        return len(re.findall(r"(?<!\\)\|", re.sub(r"`[^`]*`", "", l)))

    while i < len(lines):
        l = lines[i]
        if l.strip().startswith("```"):
            fence = not fence
        if (not fence and l.startswith("|") and i + 1 < len(lines)
                and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1])):
            want, j = cols(l), i
            while j < len(lines) and lines[j].startswith("|"):
                if cols(lines[j]) != want:
                    probs.append((j + 1, f"表格列数 {cols(lines[j])} 与表头 {want} 不一致"))
                j += 1
            i = j
            continue
        i += 1
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", action="store_true")
    ap.add_argument("--cost", action="store_true")
    ap.add_argument("--pending", action="store_true")
    ap.add_argument("--stale", type=int, default=180)
    ap.add_argument("--today", default=None)
    ap.add_argument("--tolerance", type=float, default=0.10)
    a = ap.parse_args()
    today = datetime.date.fromisoformat(a.today) if a.today else datetime.date.today()

    files = load()
    secs = {f: parse_sections(t) for f, t in files.items()}
    num2f = {re.match(r"references/(\d\d)-", f).group(1): f for f in files if f.startswith("references/")}
    names = {f: {s[2] for s in v} for f, v in secs.items()}
    errors, warns = [], []

    def size_of(n, title):
        f = num2f[n]
        for lv, raw, nn, ln, end, ch in secs[f]:
            if nn == title:
                return ch
        return None

    sk = files["SKILL.md"]
    s7 = sk[sk.index("## 7."): sk.index("## 8.")]

    if a.outline:
        for f in num2f.values():
            print(f"## {f}  共 {sum(s[5] for s in secs[f] if s[0] == 2)} 字符（不含空白）")
            for lv, raw, n, ln, end, ch in secs[f]:
                if lv >= 2:
                    print(f"{'  ' * (lv - 2)}{ch:>6}  L{ln:<4} {raw}")
        return 0

    if a.cost:
        print("SKILL.md 第 7 节各行「必要」列的读取成本（字符，不含空白；含子节全文；含多个并列场景的行取全部加总=上限）\n")
        for cells, parts in route_rows(s7, size_of):
            # 若同时列出父章节与其子节，父章节只算子节
            titles = {p[1] for p in parts if p[2] is not None}
            keep = []
            for n_, t_, sz in parts:
                f = num2f[n_]
                allsec = secs[f]
                dup = False
                for idx, s in enumerate(allsec):
                    if s[2] == t_:
                        kids = {x[2] for x in allsec[idx + 1:] if x[3] < s[4] and x[0] > s[0]}
                        if kids & titles:
                            dup = True
                if not dup:
                    keep.append((n_, t_, sz))
            tot = sum(p[2] for p in keep if p[2] is not None)
            print(f"{tot:>6}  {cells[0][:34]}")
            for _, t_, sz in keep:
                print(f"          {'?' if sz is None else sz!s:>6}  {t_}")
        return 0

    if a.pending:
        for f, t in files.items():
            if f == "SKILL.md":
                continue
            for n, l in enumerate(t.split("\n"), 1):
                for m in re.finditer("待复核", l):
                    print(f"{f}:{n}  …{l[max(0, m.start() - 46): m.end() + 8]}")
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
        # Agent Skills 规范：字段白名单、name 格式、compatibility 长度；description 不含尖括号
        allowed = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
        for k in re.findall(r"^([A-Za-z][\w-]*):", fm, re.M):
            if k not in allowed:
                errors.append(f"frontmatter 含规范之外的字段 {k}（允许：{', '.join(sorted(allowed))}）")
        if nm and (len(nm.group(1)) > 64 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nm.group(1))):
            errors.append("frontmatter name 须为小写字母、数字与连字符，且不超过 64 字符")
        cm = re.search(r'^compatibility:\s*"?(.*?)"?\s*$', fm, re.M)
        if cm and len(cm.group(1)) > 500:
            errors.append(f"compatibility 长 {len(cm.group(1))} 字符，超过 500 上限")
        if "<" in desc or ">" in desc:
            warns.append("description 含尖括号，部分加载器会拒绝")

    # 2 版本号只在 SKILL.md frontmatter
    for f, t in files.items():
        body = t.split("\n---\n", 1)[-1] if f == "SKILL.md" else t
        for m in re.finditer(r"(?<![\d.])v?\d+\.\d+\.\d+(?![\d.])", body):
            ctx = body[max(0, m.start() - 12): m.end() + 6]
            if re.search(r"GB|第\s*5\.\d|条|标准|提交|历史|标签", ctx):
                continue
            if f in ("README.md", "SKILL.md") and re.search(r"版本|vX|v\d|自 \d|起|递增|重测", ctx):
                warns.append(f"{f}: 疑似写了版本号 “{m.group(0)}”（版本号只应在 frontmatter）：…{ctx.strip()}…")

    # 3 交叉引用（含 `SKILL.md`「…」）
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
        for s in SKREF.findall(t):
            total += 1
            if s not in names["SKILL.md"]:
                errors.append(f"{f}: 断链 `SKILL.md`「{s}」")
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
    # 6b 待复核条目：只统计，提示发布前处理（不是错误）
    pending = sum(len(re.findall(r"待复核", t)) for f, t in files.items() if f != "SKILL.md")
    if pending:
        warns.append(f"共 {pending} 处“待复核”（二手转述的外部事实）；发布前对照官方原文并补核验日，或保持降级措辞（--pending 列出位置）")

    # 6c Markdown 语法自检
    for f, t in files.items():
        for ln, msg in lint_md(t):
            errors.append(f"{f}" + (f":L{ln}" if ln else "") + f" {msg}")

    # 7 章节编号连续、标题不重复（重复标题会让按名引用有歧义）
    for f, v in secs.items():
        h2 = [s for s in v if s[0] == 2]
        if f.startswith("references/"):
            seq = []
            for s in h2:
                m = re.match(r"^([%s]+)、" % CN, s[1])
                seq.append(cn2int(m.group(1)) if m else None)
            if seq != list(range(1, len(h2) + 1)):
                errors.append(f"{f}: 二级章节编号不连续或缺编号：{seq}")
        elif f == "SKILL.md":
            seq = [int(m.group(1)) if (m := re.match(r"^(\d+)\.", s[1])) else None for s in h2]
            if seq != list(range(1, len(h2) + 1)):
                errors.append(f"{f}: 二级章节编号不连续：{seq}")
        seen = {}
        for s in v:
            if s[0] >= 2:
                if s[2] in seen:
                    errors.append(f"{f}:L{s[3]} 重复标题「{s[2]}」（与 L{seen[s[2]]} 相同，按名引用会有歧义）")
                seen[s[2]] = s[3]

    # 8 「第 N 节」必须指向真实存在的 SKILL.md 章节
    n_sk = len([s for s in secs["SKILL.md"] if s[0] == 2])
    for f, t in files.items():
        pat = r"第\s*(\d+)\s*节" if f in ("SKILL.md", "README.md") else r"SKILL\.md`?「?[^「」\n]{0,8}第\s*(\d+)\s*节"
        for m in re.finditer(pat, t):
            if int(m.group(1)) > n_sk or int(m.group(1)) < 1:
                errors.append(f"{f}: 引用了不存在的 SKILL.md 第 {m.group(1)} 节（共 {n_sk} 节）")

    # 9 自称数字与实测的漂移
    body = sk.split("\n---\n", 1)[-1]
    actual = len(re.sub(r"\s", "", body))
    m = re.search(r"本文件自身（约\s*(\d+)\s*字符", sk)
    if m:
        claim = int(m.group(1))
        if abs(actual - claim) > a.tolerance * actual:
            warns.append(f"SKILL.md 第 3 节自称入口约 {claim} 字符，实测 {actual}（不含空白与 frontmatter），偏差超过 {int(a.tolerance*100)}%，请更新")
    else:
        warns.append("SKILL.md 第 3 节找不到“本文件自身（约 N 字符”的入口成本声明")

    for cells, parts in route_rows(s7, size_of):
        vals = [p[2] for p in parts if p[2] is not None]
        for p in parts:
            if p[2] is None:
                errors.append(f"第 7 节「{cells[0][:16]}」引用了不存在的章节 `{p[0]}`「{p[1]}」")
        if len(cells) < 4 or not vals:
            continue
        sums = subset_sums(vals)
        for m in re.finditer(r"≈\s*(\d+)(?:\s*[–-]\s*(\d+))?", cells[3]):
            if m.group(2):
                continue  # 区间值由各媒介单节决定，不做组合校验
            n = int(m.group(1))
            if not any(abs(s - n) <= a.tolerance * n for s in sums):
                warns.append(f"第 7 节「{cells[0][:16]}」成本列写 ≈{n}，列出的章节任意组合都对不上（容差 {int(a.tolerance*100)}%）；请用 --cost 重算")

    # 10 README 文件地图与实际文件一致；"N 类媒介"与 06 实测一致
    rd = files["README.md"]
    listed = set(re.findall(r"^\|\s*(SKILL\.md|references/\d\d|tools/[\w\.]+)\s*\|", rd, re.M))
    actual_files = {"SKILL.md"} | {f"references/{n}" for n in num2f} | {
        "tools/" + os.path.basename(x) for x in glob.glob(os.path.join(ROOT, "tools", "*")) if os.path.isfile(x) and not x.endswith(".pyc")
    }
    for x in sorted(listed - actual_files):
        errors.append(f"README 文件地图列出了不存在的 {x}")
    for x in sorted(actual_files - listed):
        warns.append(f"README 文件地图没有列出实际存在的 {x}")
    m = re.search(r"([一二三四五六七八九十]+)类媒介", rd)
    f06 = next((f for f in files if f.startswith("references/06-")), None)
    if m and f06:
        lines06 = files[f06].split("\n")
        medium = [s for s in secs[f06] if s[0] == 2 and "不可省证据" in "\n".join(lines06[s[3] - 1: s[4]])]
        if cn2int(m.group(1)) != len(medium):
            warns.append(f"README 称“{m.group(1)}类媒介”，06 中带「不可省证据」的媒介章节实测 {len(medium)} 个")

    # 11 轻量格式 lint（去掉行内代码后再看括号配对）
    for f, t in files.items():
        fence = False
        for i, l in enumerate(t.split("\n"), 1):
            if l.startswith("```"):
                fence = not fence
                continue
            if fence:
                continue
            if re.search(r"[ \t]+$", l):
                warns.append(f"{f}:L{i} 行尾空白")
            plain = re.sub(r"`[^`]*`", "", l)
            for o, c in [("「", "」"), ("（", "）"), ("〔", "〕"), ("《", "》")]:
                if plain.count(o) != plain.count(c):
                    warns.append(f"{f}:L{i} {o}{c} 不成对")
            if re.search(r"[\u4e00-\u9fff],[\u4e00-\u9fff]", plain):
                warns.append(f"{f}:L{i} 汉字之间出现半角逗号")

    print(f"引用 {total} 条；章节 {sum(len(v) for v in secs.values())} 个")
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"\n{len(errors)} 个错误，{len(warns)} 个警告")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
