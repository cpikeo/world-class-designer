#!/usr/bin/env python3
"""world-class-designer 按章节取读（可选维护工具，运行时不读取，安装时可删除 tools/）。

把 SKILL.md 第 7 节路由表里的 `NN「章节名」` 变成一条命令：只取出需要的章节，不整份加载。
只用标准库。章节取“标题行起，到下一个同级或更高级标题前”，二级章节会连同其子节一并输出。

用法：
  python3 tools/section.py 03 "断行与文本块轮廓"      # 取 03 中该章节（含子节）
  python3 tools/section.py 06 状态用语                 # 标题可只写一部分；多处命中时列出候选
  python3 tools/section.py SKILL "按任务读取参考"      # 也可取 SKILL.md 自身的章节
  python3 tools/section.py 09 --list                  # 列出该文件全部标题与字符数（不含空白）
退出码：0 成功；1 未找到；2 多处命中（需要写得更精确）。
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CN = "一二三四五六七八九十百"


def locate(key):
    if key.upper() in ("SKILL", "SKILL.MD"):
        return os.path.join(ROOT, "SKILL.md")
    hits = glob.glob(os.path.join(ROOT, "references", f"{key}-*.md"))
    return hits[0] if hits else None


def headings(lines):
    """返回 [level, raw, norm, start, end_exclusive]，忽略代码围栏内的 #。"""
    out, fence = [], False
    for i, l in enumerate(lines):
        if l.strip().startswith("```"):
            fence = not fence
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", l)
        if m and not fence:
            raw = m.group(2).strip()
            norm = re.sub(r"^[%s]+、\s*" % CN, "", raw)
            norm = re.sub(r"^\d+[.)、]\s*", "", norm).strip()
            out.append([len(m.group(1)), raw, norm, i, len(lines)])
    for a, h in enumerate(out):
        for b in range(a + 1, len(out)):
            if out[b][0] <= h[0]:
                h[4] = out[b][3]
                break
    return out


def chars(lines):
    return len(re.sub(r"\s", "", "".join(lines)))


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    path = locate(argv[1])
    if not path:
        print(f"找不到文件编号 {argv[1]}（用 01–10 或 SKILL）", file=sys.stderr)
        return 1
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    hs = headings(lines)
    rel = os.path.relpath(path, ROOT)

    if argv[2] == "--list":
        for lv, raw, norm, a, b in hs:
            if lv >= 2:
                print(f"{chars(lines[a:b]):>6}  L{a + 1:<4} {'  ' * (lv - 2)}{raw}")
        return 0

    q = argv[2].strip()
    exact = [h for h in hs if h[2] == q or h[1] == q]
    cands = exact or [h for h in hs if q in h[1]]
    if not cands:
        print(f"{rel} 中没有标题包含「{q}」；用 --list 查看全部标题", file=sys.stderr)
        return 1
    if len(cands) > 1:
        print(f"「{q}」在 {rel} 中命中 {len(cands)} 处，请写得更精确：", file=sys.stderr)
        for lv, raw, norm, a, b in cands:
            print(f"  L{a + 1}  {raw}", file=sys.stderr)
        return 2
    lv, raw, norm, a, b = cands[0]
    body = lines[a:b]
    while body and not body[-1].strip():
        body.pop()
    print(f"<!-- {rel} L{a + 1}-L{a + len(body)}，{chars(body)} 字符（不含空白） -->")
    print("\n".join(body))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
