# -*- coding: utf-8 -*-
"""
GUI 冒烟测试
============

创建主窗口、切换全部标签页、套用每个预设，然后自动关闭。
不需要显示器交互，CI 环境下（有 Xvfb / 桌面会话）也能跑。

用法:
    python tests/test_gui.py

Author: TobyLee
"""
import os
import sys


if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import bottuner  # noqa: E402
from spec import PRESET_ORDER  # noqa: E402


def main():
    app = bottuner.BotTunerApp()
    app.update_idletasks()
    app.update()

    ok = True

    def check(name, cond, extra=""):
        nonlocal ok
        print(f"  {'OK  ' if cond else 'FAIL'} {name} {extra}")
        ok &= bool(cond)

    print("[控件数量]")
    check("参数行 = 28", len(app._rows) == 28, f"实际 {len(app._rows)}")
    check("档位 = 8", len(app._look_vars) == 8, f"实际 {len(app._look_vars)}")
    check("武器行 = 6", len(app._atk_vars) == 6, f"实际 {len(app._atk_vars)}")
    check("cfg 项 = 8", len(app._cfg_vars) == 8, f"实际 {len(app._cfg_vars)}")

    print("\n[标签页切换]")
    for i in range(len(app.nb.tabs())):
        app.nb.select(i)
        app.update_idletasks()
        app.update()
    check("全部标签页可切换", True)

    print("\n[预设套用]")
    for name in PRESET_ORDER:
        app.apply_preset(name)
        app.update_idletasks()
        check(f"{name}", True,
              f"reaction={app._rows['reaction_time'].get():.2f}")

    print("\n[主题切换]")
    for t in ("dracula-dark", "bootstrap-light", "nord-dark"):
        try:
            app.theme_name.set(t)
            app._on_theme()
            app.update_idletasks()
            check(f"主题 {t}", True)
        except Exception as e:
            check(f"主题 {t}", False, str(e))

    app.destroy()
    print("\n" + ("全部通过" if ok else "存在失败项"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())