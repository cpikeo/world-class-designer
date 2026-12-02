#!/usr/bin/env python3
"""引用完整性检查（维护用，运行时不加载）。

解决什么问题：改标题、删章节、增删文件后，引用悬空、归属重复、文件地图漂移无人发现。
输入：仓库根目录下的 SKILL.md、README.md、references/*.md。
输出的客观事实：引用条数；失败项（悬空引用、重复标题、地图缺项、版本号散落）；各文件字符数（加载成本的事实，不含好坏判断）。
不能判断什么：任何设计内容的好坏、规则是否有用、路由是否合理、文字是否冗余。PASS 只表示引用与归属在形式上成立。
何时使用：改标题或删章节之后；发布前一次。

用法：python3 scripts/check_refs.py
检查：
  1. 正文中形如  `02`「标题」 的引用，标题必须是目标文件里真实存在的标题（含三级标题；允许只写冒号前的短名）；
  2. 同一标题不得出现在多个文件的二级/三级标题里（归属 = 标题，必须唯一）；
  3. references/ 下每个文件都在 README 文件地图与 SKILL.md 路由中出现，且编号引用都指向真实文件；
  4. 版本号只在 SKILL.md frontmatter 出现（README 的追溯说明除外）。
退出码 0 = 全部通过，1 = 有失败项。
"""
import glob, os, re, sys, collections

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(os.path.join(root, p), encoding="utf8").read()
refs = {os.path.basename(p)[:2]: p for p in sorted(glob.glob(os.path.join(root, "references", "*.md")))}
refs = {k: os.path.relpath(v, root) for k, v in refs.items()}
files = {"SK": "SKILL.md", "RM": "README.md", **refs}
text = {k: rd(v) for k, v in files.items()}
norm = lambda s: re.sub(r"^(?:[一二三四五六七八九十]+、|\d+\.\s*)", "", s).strip()
heads = {k: [norm(m.group(2)) for m in re.finditer(r"^(#{2,3})\s+(.*)$", t, re.M)] for k, t in text.items()}
errors = []

# 1 引用解析
total = 0
for k, t in text.items():
    for m in re.finditer(r"`(0[1-9]|SKILL\.md)`\s*((?:「[^」]+」[、，和及与或/ ]*)+)", t):
        tgt = "SK" if m.group(1) == "SKILL.md" else m.group(1)
        if tgt not in heads:
            errors.append(f"{files[k]}: 引用了不存在的文件编号 {m.group(1)}"); continue
        for title in re.findall(r"「([^」]+)」", m.group(2)):
            total += 1
            if not any(title == h or h.startswith(title + "：") for h in heads[tgt]):
                errors.append(f"{files[k]}: `{m.group(1)}`「{title}」 在目标文件中没有同名标题")


# 1b 路由表单元格：`NN` 之后同一格内的所有「标题」都是引用（含「加「…」」这类续写）
for line in text["SK"].split("\n"):
    if not line.startswith("|"):
        continue
    for cell in line.strip("|").split("|"):
        tgt = None
        for tok in re.finditer(r"`(0[1-9])`|「([^」]+)」", cell):
            if tok.group(1):
                tgt = tok.group(1)
            elif tgt and tgt in heads:
                total += 1
                title = tok.group(2)
                if not any(title == h or h.startswith(title + "：") for h in heads[tgt]):
                    errors.append(f"SKILL.md 路由表: `{tgt}`「{title}」 在目标文件中没有同名标题")

# 2 标题唯一
owner = collections.defaultdict(set)
for k in ["SK", *refs]:
    for h in heads[k]:
        owner[h].add(k)
for h, ks in owner.items():
    if len(ks) > 1:
        errors.append(f"标题重复，归属不唯一：「{h}」出现在 {sorted(ks)}")

# 3 文件地图
for k, p in refs.items():
    if os.path.basename(p) not in text["RM"] and f"`references/{k}`" not in text["RM"] and f"`{k}`" not in text["RM"]:
        errors.append(f"README 文件地图缺少 {p}")
    if f"`{k}`" not in text["SK"]:
        errors.append(f"SKILL.md 路由中没有引用 {p}")

# 4 版本号唯一来源
ver = re.search(r'version:\s*"([^"]+)"', text["SK"])
if not ver:
    errors.append("SKILL.md frontmatter 缺少 metadata.version")
for k in refs:
    if re.search(r"\bv?\d+\.\d+\.\d+\b", text[k]):
        errors.append(f"{refs[k]} 含版本号样式的字符串，版本号应只在 SKILL.md frontmatter")

print("字符数（含空白）：" + "，".join(f"{files[k]} {len(text[k])}" for k in files) + f"，合计 {sum(len(t) for t in text.values())}")
print(f"引用 {total} 条，文件 {len(files)} 个，版本 {ver.group(1) if ver else '?'}")
for e in errors:
    print("FAIL", e)
print("PASS" if not errors else f"{len(errors)} 项失败")
sys.exit(1 if errors else 0)
