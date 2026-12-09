# -*- coding: utf-8 -*-
"""
打包脚本 —— 生成免安装的可分发版本
==================================

用法:
    python build_exe.py            # 两种模式都构建
    python build_exe.py onedir     # 只构建文件夹版
    python build_exe.py onefile    # 只构建单文件版

产物:
    dist/CS2BotTuner/            文件夹版（推荐，启动快）
    dist/CS2BotTuner.exe         单文件版（方便传输）
    CS2BotTuner-onedir.zip
    CS2BotTuner-onefile.zip

两种版本都**自带 Python 运行时**，最终用户不需要安装 Python 或任何依赖。

Author : TobyLee

说明:
    onedir 用 --contents-directory _internal 打包，exe + _internal 必须一起分发。
    onefile 用 --runtime-tmpdir . 让解压目录落在 exe 旁边，
    避免部分环境（TEMP 不可写）报 "Could not create temporary directory"。
"""
import os
import sys
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

NAME = "CS2BotTuner"
SRC = os.path.join(HERE, "src")


def clean():
    for d in ("build", "dist", "__pycache__",
              os.path.join("src", "__pycache__"),
              os.path.join("src", "ui", "__pycache__")):
        p = os.path.join(HERE, d)
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
    for f in os.listdir(HERE):
        if f.endswith(".spec"):
            os.remove(os.path.join(HERE, f))


def _common():
    return [
        "--noconfirm", "--clean",
        "--paths", SRC,
        "--hidden-import", "botcore",
        "--hidden-import", "spec",
        "--hidden-import", "ui.widgets",
        "--hidden-import", "ttkbootstrap",
        "--collect-all", "ttkbootstrap",
    ]


def build_onedir():
    print("\n" + "=" * 60)
    print("构建文件夹版 (onedir)")
    print("=" * 60)
    cmd = [sys.executable, "-m", "PyInstaller",
           "--onedir", "--windowed",
           "--contents-directory", "_internal",
           "--name", NAME] + _common() + [os.path.join(HERE, "run.py")]
    r = subprocess.run(cmd)
    return r.returncode == 0


def build_onefile():
    print("\n" + "=" * 60)
    print("构建单文件版 (onefile)")
    print("=" * 60)
    cmd = [sys.executable, "-m", "PyInstaller",
           "--onefile", "--windowed",
           "--runtime-tmpdir", ".",
           "--name", NAME + "_单文件"] + _common() + [os.path.join(HERE, "run.py")]
    r = subprocess.run(cmd)
    return r.returncode == 0


def add_docs(folder):
    for f in ("README.md", "LICENSE"):
        src = os.path.join(HERE, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(folder, f))
    # 附带一份快速上手
    quick = os.path.join(folder, "使用说明.txt")
    with open(quick, "w", encoding="utf-8-sig") as fp:
        fp.write(
            "CS2-Adjust for BOT-Improve\n"
            "作者：TobyLee\n\n"
            "【直接使用】\n"
            "  双击 CS2BotTuner.exe 即可运行。\n"
            "  本程序已自带 Python 运行时，不需要安装 Python 或任何依赖。\n\n"
            "【注意】\n"
            "  文件夹版：exe 与 _internal 目录必须放在一起，不要单独拷走 exe。\n"
            "  单文件版：只有一个 exe，首次启动会自解压，稍慢几秒。\n\n"
            "【使用步骤】\n"
            "  1. 关闭 CS2 服务器和 Panel.exe\n"
            "  2. 启动本程序，确认顶部 VPK 路径指向 overrides\\botprofile.vpk\n"
            "  3. 选预设或手动调参数\n"
            "  4. 依次点：应用到 VPK → 同步难度库 → 写入 CFG\n"
            "  5. 重开服务器，控制台执行 exec my_bot_normal_config.cfg\n\n"
            "详细说明见 README.md\n"
        )


def package_onedir():
    d = os.path.join(HERE, "dist", NAME)
    if not os.path.isdir(d):
        return None
    add_docs(d)
    z = os.path.join(HERE, NAME + "-onedir")
    if os.path.exists(z + ".zip"):
        os.remove(z + ".zip")
    shutil.make_archive(z, "zip", os.path.join(HERE, "dist"), NAME)
    size = os.path.getsize(z + ".zip") / 1024 / 1024
    print(f"  -> {z}.zip  ({size:.1f} MB)")
    return z + ".zip"


def package_onefile():
    exe = os.path.join(HERE, "dist", NAME + "_单文件.exe")
    if not os.path.exists(exe):
        return None
    stage = os.path.join(HERE, "dist", "_stage_onefile")
    os.makedirs(stage, exist_ok=True)
    shutil.copy2(exe, os.path.join(stage, NAME + ".exe"))
    add_docs(stage)
    z = os.path.join(HERE, NAME + "-onefile")
    if os.path.exists(z + ".zip"):
        os.remove(z + ".zip")
    shutil.make_archive(z, "zip", os.path.join(HERE, "dist"), "_stage_onefile")
    shutil.rmtree(stage, ignore_errors=True)
    size = os.path.getsize(z + ".zip") / 1024 / 1024
    print(f"  -> {z}.zip  ({size:.1f} MB)")
    return z + ".zip"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    clean()
    made = []

    if mode in ("all", "onedir"):
        if build_onedir():
            p = package_onedir()
            if p:
                made.append(p)

    if mode in ("all", "onefile"):
        if build_onefile():
            p = package_onefile()
            if p:
                made.append(p)

    print("\n" + "=" * 60)
    print("完成")
    for m in made:
        print("  ", m, f"({os.path.getsize(m)/1024/1024:.1f} MB)")
    if not made:
        print("  没有产出，请检查上面的错误")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
