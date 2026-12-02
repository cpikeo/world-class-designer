#!/usr/bin/env python3
"""world-class-designer 包完整性校验器（发布前运行，不是运行时依赖）。

只依赖 Python 3 标准库。用法：
    python3 tools/verify_pack.py            # 校验当前技能包（脚本所在目录的上一级）
    python3 tools/verify_pack.py <包目录>   # 校验指定目录
    python3 tools/verify_pack.py --json     # 以 JSON 输出结果

校验的是客观事实：文件、标题、引用、归属、路由、表格结构、括号配对。
它不评价设计质量；通过只说明包内部自洽，不说明规则本身正确。
退出码：0 无错误；1 存在错误。警告不影响退出码。
"""
import glob, json, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
AS_JSON = "--json" in sys.argv
ROOT = os.path.abspath(args[0]) if args else os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

errors, warns, stats = [], [], {}
def err(code, msg): errors.append({"code": code, "msg": msg})
def warn(code, msg): warns.append({"code": code, "msg": msg})
def read(rel): return open(os.path.join(ROOT, rel), encoding="utf8").read()
def norm(h): return re.sub(r"^[一二三四五六七八九十]+、\s*", "", h.strip())
def bigrams(s):
    s = re.sub(r"[\W_]", "", s)
    return {s[i:i+2] for i in range(len(s) - 1)} or {s}

# 1 文件布局 ------------------------------------------------------------
need = ["SKILL.md", "README.md", "LICENSE"]
for f in need:
    if not os.path.isfile(os.path.join(ROOT, f)): err("L1", f"缺少文件 {f}")
refs = sorted(glob.glob(os.path.join(ROOT, "references", "*.md")))
refs = [os.path.relpath(p, ROOT).replace(os.sep, "/") for p in refs]
nums = []
for p in refs:
    m = re.match(r"references/(\d\d)-[a-z0-9\-]+\.md$", p)
    if not m: err("L2", f"参考文件命名不合规：{p}")
    else: nums.append(int(m.group(1)))
if nums != list(range(1, len(nums) + 1)): err("L3", f"参考文件编号应从 01 连续递增，实际 {nums}")
numfile = {}
for _p in refs:
    _m = re.match(r"references/(\d\d)", _p)
    if _m: numfile[_m.group(1)] = _p
stats["reference_files"] = len(refs)
if not os.path.isfile(os.path.join(ROOT, "SKILL.md")):
    out = {"errors": errors, "warnings": warns, "stats": stats}
    print(json.dumps(out, ensure_ascii=False, indent=2) if AS_JSON else "缺少 SKILL.md"); sys.exit(1)

texts = {p: read(p) for p in ["SKILL.md", "README.md"] + refs}

# 2 frontmatter ----------------------------------------------------------
fm = re.match(r"^---\n(.*?)\n---\n", texts["SKILL.md"], re.S)
if not fm: err("F1", "SKILL.md 缺少 YAML frontmatter")
else:
    body = fm.group(1)
    if not re.search(r"^name:\s*world-class-designer\s*$", body, re.M): err("F2", "frontmatter name 必须为 world-class-designer")
    v = re.search(r'version:\s*"?(\d+\.\d+\.\d+)"?', body)
    if not v: err("F3", "frontmatter 缺少 metadata.version（语义化版本）")
    else: stats["version"] = v.group(1)
    if not re.search(r"^description:", body, re.M): err("F4", "frontmatter 缺少 description")
for p in refs:
    if re.search(r"metadata\.version|^version:", texts[p], re.M): err("F5", f"{p} 不应重复写版本号")

# 3 标题 ----------------------------------------------------------------
heads, h2s = {}, {}
for p, t in texts.items():
    in_code, hs, h2 = False, [], []
    for line in t.split("\n"):
        if line.startswith("```"): in_code = not in_code
        if in_code: continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            hs.append((len(m.group(1)), norm(m.group(2)), m.group(2)))
            if len(m.group(1)) == 2: h2.append(m.group(2))
    heads[p], h2s[p] = hs, h2
    if in_code: err("S0", f"{p} 存在未闭合的代码围栏")
CN = "一二三四五六七八九十"
def cn(n):
    if n <= 10: return CN[n-1]
    if n < 20: return "十" + CN[n-11]
    t, u = divmod(n, 10); return CN[t-1] + "十" + (CN[u-1] if u else "")
for p in refs:
    for i, raw in enumerate(h2s[p], 1):
        m = re.match(r"^([一二三四五六七八九十]+)、", raw)
        if not m or m.group(1) != cn(i): err("S1", f"{p} 第 {i} 个二级标题编号应为“{cn(i)}、”：{raw[:24]}")
    seen = {}
    for lvl, title, raw in heads[p]:
        if lvl >= 2:
            if title in seen: err("S2", f"{p} 标题重复（引用会有歧义）：{title}")
            seen[title] = 1

# 4 交叉引用（精确匹配）------------------------------------------------
H = {p: {t for _, t, _ in heads[p]} for p in texts}
ref_total, ref_bad = 0, 0
pat = re.compile(r"`(\d\d)`\s*((?:「[^」]+」[、，,与和或及＋+/／；;（）\s]*)+)")
for p, t in texts.items():
    for m in pat.finditer(t):
        f = numfile.get(m.group(1))
        for title in re.findall(r"「([^」]+)」", m.group(2)):
            ref_total += 1
            if not f: err("R1", f"{p} 引用了不存在的文件 {m.group(1)}：「{title}」"); ref_bad += 1
            elif title not in H[f]: err("R2", f"{p} 引用 `{m.group(1)}`「{title}」在 {f} 中找不到精确同名标题"); ref_bad += 1
    for m in re.finditer(r"`SKILL\.md`\s*第\s*(\d+)\s*节", t):
        n = int(m.group(1))
        if n < 1 or n > len(h2s["SKILL.md"]): err("R3", f"{p} 引用了不存在的 SKILL.md 第 {n} 节")
    for m in re.finditer(r"references/(\d\d)-[A-Za-z0-9\-]+\.md", t):
        if not os.path.isfile(os.path.join(ROOT, m.group(0))): err("R4", f"{p} 提到的文件不存在：{m.group(0)}")
stats["cross_refs"], stats["cross_refs_broken"] = ref_total, ref_bad

# 5 归属声明 -------------------------------------------------------------
claims_total = 0
for p in refs:
    m = re.search(r"本文件拥有：(.*?)。", texts[p])
    if not m: err("O1", f"{p} 缺少首段“本文件拥有：”声明"); continue
    claims = [re.sub(r"（[^）]*）", "", c).strip() for c in m.group(1).split("、") if c.strip()]
    claims_total += len(claims)
    hb = [bigrams(t) for _, t, _ in heads[p][1:]]
    for c in claims:
        cb = bigrams(c)
        if not any(len(cb & b) / max(len(cb), 1) >= 0.6 for b in hb): err("O2", f"{p} 声明拥有“{c}”，但正文没有对应章节")
    for raw in h2s[p]:
        t = norm(raw); tb = bigrams(t)
        ok = any(len(bigrams(re.sub(r"（[^）]*）", "", c)) & tb) / max(len(bigrams(re.sub(r"（[^）]*）", "", c))), 1) >= 0.6 or
                 len(bigrams(re.sub(r"（[^）]*）", "", c)) & tb) / max(len(tb), 1) >= 0.6 for c in claims)
        if not ok: err("O3", f"{p} 二级章节“{t}”没有被任何归属声明覆盖")
stats["ownership_claims"] = claims_total

# 6 路由：每个参考二级章节必须被 SKILL.md 引用 ---------------------------
sk = texts["SKILL.md"]
orphans = 0
for p in refs:
    for raw in h2s[p]:
        t = norm(raw)
        if f"「{t}」" not in sk: err("T1", f"{p} 二级章节“{t}”没有被 SKILL.md 路由表引用（无入口）"); orphans += 1
stats["unrouted_h2"] = orphans
stats["h2_total"] = sum(len(h2s[p]) for p in refs)
stats["h3_total"] = sum(1 for p in refs for l, _, _ in heads[p] if l == 3)

# 7 README 一致性 ---------------------------------------------------------
rd = texts["README.md"]
for p in refs:
    n = re.match(r"references/(\d\d)", p).group(1)
    if not re.search(r"references/" + n + r"\b", rd): err("D1", f"README 文件地图缺少 references/{n}")
m = re.search(r"references/01[`\s]*[–\-—～~至]+\s*(?:references/)?(\d\d)", rd)
if m and int(m.group(1)) != len(refs): err("D2", f"README 写到 references/{m.group(1)}，实际共 {len(refs)} 个参考文件")

# 8 表格结构 --------------------------------------------------------------
tbl_bad = 0
for p, t in texts.items():
    lines, in_code = t.split("\n"), False
    i = 0
    while i < len(lines):
        if lines[i].startswith("```"): in_code = not in_code
        if not in_code and lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|\s*$", lines[i+1]):
            cols = lines[i].count("|") - lines[i].count("\\|")
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                c = lines[j].count("|") - lines[j].count("\\|")
                if c != cols: err("B1", f"{p}:{j+1} 表格列数与表头不一致（{c} ≠ {cols}）"); tbl_bad += 1
                j += 1
            i = j; continue
        i += 1
stats["table_row_errors"] = tbl_bad

# 9 括号与占位 -------------------------------------------------------------
for p, t in texts.items():
    in_code = False
    for n, line in enumerate(t.split("\n"), 1):
        if line.startswith("```"): in_code = not in_code
        if in_code: continue
        if line.count("「") != line.count("」"): err("P1", f"{p}:{n} 「」 不配对")
        if line.count("（") != line.count("）"): warn("P2", f"{p}:{n} （） 不配对")
        if re.search(r"TODO|TBD|待补充|XXX|lorem ipsum", line, re.I): err("P3", f"{p}:{n} 存在占位文字")

# 输出 ---------------------------------------------------------------------
res = {"root": ROOT, "errors": errors, "warnings": warns, "stats": stats}
if AS_JSON:
    print(json.dumps(res, ensure_ascii=False, indent=2))
else:
    print(f"校验目录：{ROOT}")
    print("统计：" + "；".join(f"{k}={v}" for k, v in stats.items()))
    for e in errors: print(f"[错误 {e['code']}] {e['msg']}")
    for w in warns: print(f"[警告 {w['code']}] {w['msg']}")
    print("结果：" + ("通过（0 错误）" if not errors else f"未通过（{len(errors)} 个错误）") + f"，{len(warns)} 个警告")
sys.exit(1 if errors else 0)
