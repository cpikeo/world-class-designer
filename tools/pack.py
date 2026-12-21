#!/usr/bin/env python3
"""world-class-designer 打包与安装（可选维护工具，运行时不读取，安装时可删除 tools/）。

只用标准库。打包前先跑 check_package.py，有 ERROR 就拒绝打包。

用法：
  python3 tools/pack.py                       # 完整包：SKILL.md、README、LICENSE、references/、tools/
  python3 tools/pack.py --runtime             # 运行包：只含 SKILL.md、references/、LICENSE
  python3 tools/pack.py --out dist            # 指定输出目录（默认当前目录）
  python3 tools/pack.py --install ~/.claude/skills   # 把运行包直接安装到某个 skills 目录

压缩包内顶层目录固定为 world-class-designer/，解压即得到可放进 skills 目录的结构。
时间戳固定为 1980-01-01，相同内容得到相同的包，便于比对。
"""
import argparse, glob, hashlib, os, re, shutil, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "world-class-designer"


def version():
    with open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8") as f:
        m = re.search(r'version:\s*"(\d+\.\d+\.\d+)"', f.read())
    return m.group(1) if m else "0.0.0"


def collect(runtime):
    files = ["SKILL.md", "LICENSE"] + sorted(
        os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "references", "*.md"))
    )
    if not runtime:
        files += ["README.md"] + sorted(
            os.path.relpath(p, ROOT)
            for p in glob.glob(os.path.join(ROOT, "tools", "*"))
            if os.path.isfile(p) and not p.endswith(".pyc")
        )
    return sorted(set(files), key=lambda x: (x != "SKILL.md", x))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", action="store_true", help="只打运行所需文件")
    ap.add_argument("--out", default=".", help="输出目录")
    ap.add_argument("--install", default=None, help="把运行包复制到该 skills 目录下")
    ap.add_argument("--skip-check", action="store_true", help="跳过打包前检查（不推荐）")
    a = ap.parse_args()

    if not a.skip_check:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_package.py")], capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout)
            print("检查有 ERROR，拒绝打包。", file=sys.stderr)
            return 1

    if a.install:
        dest = os.path.join(os.path.expanduser(a.install), NAME)
        if os.path.exists(dest):
            shutil.rmtree(dest)
        for rel in collect(True):
            dst = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, rel), dst)
        print(f"已安装到 {dest}（运行包，不含 README 与 tools/）")
        return 0

    os.makedirs(a.out, exist_ok=True)
    suffix = "-runtime" if a.runtime else ""
    path = os.path.join(a.out, f"{NAME}-v{version()}{suffix}.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in collect(a.runtime):
            info = zipfile.ZipInfo(f"{NAME}/{rel}", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(os.path.join(ROOT, rel), "rb") as f:
                z.writestr(info, f.read())
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print(f"已生成 {path}（{os.path.getsize(path)} 字节，{len(collect(a.runtime))} 个文件）")
    print(f"sha256  {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
