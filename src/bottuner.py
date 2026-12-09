# -*- coding: utf-8 -*-
"""
CS2-Adjust for BOT-Improve
==========================
CS2 机器人难度调节器 —— 图形界面主程序

Author : TobyLee
License: MIT
"""
import os
import re
import sys
import json
import shutil
import traceback
import tkinter as tk

try:
    import ttkbootstrap as ttk
    from ttkbootstrap.constants import *
    HAS_TTKBOOTSTRAP = True
except ImportError:  # 没装 ttkbootstrap 时退回原生 ttk
    import tkinter.ttk as ttk
    from tkinter.ttk import *
    HAS_TTKBOOTSTRAP = False

from tkinter import filedialog, messagebox

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import botcore
from spec import (PARAM_SPEC, LOOK_SPEC, ATTACK_FIELDS, ATTACK_ROWS,
                  PRESETS_LOOK, PRESETS_DEFAULT, PRESET_ORDER)
from ui.widgets import ToolTip, Section, ParamRow, AttackRow, ScrollFrame

TIERS = botcore.TIERS

APP_NAME = "CS2-Adjust for BOT-Improve"
APP_VERSION = "2.1"
AUTHOR = "TobyLee"

DEFAULT_ROOT = r"D:\cs2bot"
DEFAULT_VPK = os.path.join(DEFAULT_ROOT, "overrides", "botprofile.vpk")
CFG_DIR = os.path.join(DEFAULT_ROOT, "cfg")
OVR_DIR = os.path.join(DEFAULT_ROOT, "overrides")

THEMES = [
    "nord-dark", "nord-light",
    "bootstrap-dark", "bootstrap-light",
    "dracula-dark", "dracula-light",
    "tokyo-night-dark", "tokyo-night-light",
    "solarized-dark", "solarized-light",
    "gruvbox-dark", "gruvbox-light",
    "one-dark", "one-light",
    "catppuccin-dark", "catppuccin-light",
    "everforest-dark", "everforest-light",
]

CFG_FIELDS = [
    ("bot_difficulty", "难度档", 0, 5, "", "官方难度档位 0~5，5 最难"),
    ("vision", "最大视野距离", 500, 30000, "单位",
     "30000 等于全图透视；2200 只能看见附近"),
    ("spring", "弹簧转向速度", 50, 30000, "",
     "999999 = 零延迟转身锁人，这是 180° 瞬秒的根源"),
    ("spring_th", "弹簧阈值", 30, 360, "度",
     "359 表示整圈 360° 都不打折"),
    ("dot", "视锥判定", -1.0, 1.0, "",
     "-1 = 无视朝向 360° 全知；0.7 ≈ 只认正前方 45°"),
    ("jump", "连跳惩罚", 0.0, 3.0, "秒", "0 = 可以无限跳着开枪"),
    ("stam", "跳跃体力消耗", 0.0, 1.0, "", "0 = 跳跃无代价"),
    ("duck", "蹲间隔", 0.0, 2.0, "秒", "0 = 可以无限蹲跳"),
]

# 预设同时设置服务器 cvar，保持两层一致
CFG_BASELINE = {
    "原版（锁头）": dict(bot_difficulty=5, vision=30000, spring=999999,
                    spring_th=359, dot=-1.0, jump=0.0, stam=0.0, duck=0.0),
    "第一轮（高手）": dict(bot_difficulty=3, vision=4200, spring=640,
                     spring_th=160, dot=0.4, jump=0.5, stam=0.09, duck=0.3),
    "第二轮（很软）": dict(bot_difficulty=1, vision=2200, spring=260,
                     spring_th=90, dot=0.7, jump=1.2, stam=0.25, duck=0.6),
    "菜鸟（很弱）": dict(bot_difficulty=0, vision=1500, spring=120,
                    spring_th=60, dot=0.85, jump=2.0, stam=0.4, duck=0.9),
}

SHORT_PRESET = {
    "原版（锁头）": ("原版锁头", "secondary-outline", "官方原始数值：几乎无限加速度、零反应延迟"),
    "第一轮（高手）": ("高手", "info", "接近 faceit 8~10 的手感"),
    "第二轮（很软）": ("很软", "primary", "明显迟钝、会马枪、转身慢"),
    "菜鸟（很弱）": ("菜鸟", "success", "非常弱，适合练枪"),
}


def patch_cfg(path, v):
    """把 cvar 值写进 cfg 文件，返回修改处数"""
    txt = open(path, "rb").read().decode("utf-8", "surrogateescape")
    pairs = [
        (r"(?m)^(\s*bot_difficulty\s+)\d+", str(int(v["bot_difficulty"]))),
        (r"(?m)^(\s*custom_bot_difficulty\s+)\d+", str(int(v["bot_difficulty"]))),
        (r"(?m)^(\s*bot_max_vision_distance_override\s+)[\d.]+", str(int(v["vision"]))),
        (r"(?m)^(\s*bot_coop_idle_max_vision_distance\s+)[\d.]+", str(int(v["vision"] * 0.72))),
        (r"(?m)^(\s*nav_max_view_distance\s+)[\d.]+", "%.6f" % v["vision"]),
        (r"(?m)^(\s*nav_smooth_spring_yaw_rotation_speed\s+)[\d.]+", "%.6f" % v["spring"]),
        (r"(?m)^(\s*nav_smooth_spring_yaw_threshold\s+)[\d.]+", "%.6f" % v["spring_th"]),
        (r"(?m)^(\s*nav_potentially_visible_dot_tolerance\s+)-?[\d.]+", "%.6f" % v["dot"]),
        (r"(?m)^(\s*sv_jump_spam_penalty_time\s+)[\d.]+", "%g" % v["jump"]),
        (r"(?m)^(\s*sv_staminajumpcost\s+)[\d.]+", "%g" % v["stam"]),
        (r"(?m)^(\s*sv_timebetweenducks\s+)[\d.]+", "%g" % v["duck"]),
    ]
    n = 0
    for pat, val in pairs:
        txt, c = re.subn(pat, lambda m, val=val: m.group(1) + val, txt)
        n += c
    open(path, "wb").write(txt.encode("utf-8", "surrogateescape"))
    return n


class BotTunerApp(ttk.Window):
    def __init__(self, theme="nord-dark"):
        if HAS_TTKBOOTSTRAP:
            super().__init__(title=f"{APP_NAME}  v{APP_VERSION}", themename=theme)
        else:
            super().__init__()
            self.title(f"{APP_NAME}  v{APP_VERSION}")

        self._fit_window()

        self.theme_name = tk.StringVar(value=theme)
        self.vpk_path = tk.StringVar(value=DEFAULT_VPK)
        self.jitter = tk.IntVar(value=0)
        self.search = tk.StringVar()
        self.status = tk.StringVar(value="就绪 · 请先载入 VPK")
        self.diag = tk.StringVar(value="")

        self.text = ""
        self._dirty = False
        self._rows = {}
        self._look_vars = {}
        self._atk_vars = {}
        self._atk_rows = []
        self._cfg_vars = {}
        self._scrolls = []

        self._build()
        self._load_silent()
        self._refresh_diag()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── 窗口尺寸：按屏幕自适应，避免小屏超出 ──
    def _fit_window(self):
        try:
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
        except Exception:
            sw, sh = 1366, 768
        w = max(980, min(1440, int(sw * 0.88)))
        h = max(640, min(980, int(sh * 0.88)))
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2 - 20)
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.minsize(980, 640)

    # ══════════════════ 布局 ══════════════════
    def _build(self):
        self._build_menu()
        self._build_header()
        self._build_toolbar()
        self._build_notebook()
        self._build_footer()

    def _build_menu(self):
        """菜单栏：放导入导出等次要操作，避免工具栏拥挤"""
        menubar = tk.Menu(self, tearoff=0)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="载入 VPK…        Ctrl+O", command=self.browse)
        m_file.add_command(label="重新读取            Ctrl+R", command=self.reload)
        m_file.add_separator()
        m_file.add_command(label="导出配置…          Ctrl+S", command=self.export_config)
        m_file.add_command(label="导入配置…          Ctrl+I", command=self.import_config)
        m_file.add_separator()
        m_file.add_command(label="还原备份", command=self.restore)
        m_file.add_separator()
        m_file.add_command(label="退出", command=self._on_close)
        menubar.add_cascade(label="文件", menu=m_file)

        m_apply = tk.Menu(menubar, tearoff=0)
        m_apply.add_command(label="应用到 VPK          F5", command=self.save_vpk)
        m_apply.add_command(label="同步难度库          F6", command=self.save_all_tiers)
        m_apply.add_command(label="写入 CFG            F7", command=self.save_cfg)
        menubar.add_cascade(label="应用", menu=m_apply)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="关于", command=self._show_about)
        menubar.add_cascade(label="帮助", menu=m_help)

        self.configure(menu=menubar)

        # 快捷键
        self.bind_all("<Control-o>", lambda _e: self.browse())
        self.bind_all("<Control-r>", lambda _e: self.reload())
        self.bind_all("<Control-s>", lambda _e: self.export_config())
        self.bind_all("<Control-i>", lambda _e: self.import_config())
        self.bind_all("<F5>", lambda _e: self.save_vpk())
        self.bind_all("<F6>", lambda _e: self.save_all_tiers())
        self.bind_all("<F7>", lambda _e: self.save_cfg())

    def _show_about(self):
        messagebox.showinfo(
            "关于",
            f"{APP_NAME}\n版本 {APP_VERSION}\n\n"
            f"作者：{AUTHOR}\n许可证：MIT\n\n"
            "用于调节 CS2 机器人的瞄准与感知参数，\n"
            "把「外挂级锁头」调回正常玩家水平。\n\n"
            "详细说明见项目 README.md")

    def _build_header(self):
        head = ttk.Frame(self, padding=(14, 8, 14, 4))
        head.pack(fill="x")

        left = ttk.Frame(head)
        left.pack(side="left")
        ttk.Label(left, text=APP_NAME, font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Label(left, text=f"v{APP_VERSION}", bootstyle="secondary",
                  font=("Segoe UI", 9)).pack(side="left", padx=(8, 0))
        ttk.Label(left, text=f"by {AUTHOR}", bootstyle="secondary",
                  font=("Segoe UI", 9)).pack(side="left", padx=(8, 0))

        right = ttk.Frame(head)
        right.pack(side="right")
        ttk.Label(right, text="主题", bootstyle="secondary").pack(side="left", padx=(0, 6))
        cb = ttk.Combobox(right, textvariable=self.theme_name, values=THEMES,
                          width=17, state="readonly")
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", self._on_theme)

        ttk.Separator(self, orient="horizontal").pack(fill="x")

    def _build_toolbar(self):
        bar = ttk.Frame(self, padding=(14, 8, 14, 4))
        bar.pack(fill="x")

        # 第一行：VPK 路径
        r1 = ttk.Frame(bar)
        r1.pack(fill="x", pady=(0, 6))
        ttk.Label(r1, text="VPK", width=5, bootstyle="secondary").pack(side="left")
        ttk.Entry(r1, textvariable=self.vpk_path).pack(
            side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(r1, text="浏览", bootstyle="secondary-outline", width=6,
                   command=self.browse).pack(side="left", padx=2)
        ttk.Button(r1, text="载入", bootstyle="info", width=6,
                   command=self.load).pack(side="left", padx=2)
        ttk.Button(r1, text="重载", bootstyle="secondary-outline", width=6,
                   command=self.reload).pack(side="left", padx=2)
        ttk.Button(r1, text="还原", bootstyle="warning-outline", width=6,
                   command=self.restore).pack(side="left", padx=2)

        # 第二行：预设 / 抖动 / 搜索 / 配置
        r2 = ttk.Frame(bar)
        r2.pack(fill="x")

        ttk.Label(r2, text="预设", width=5, bootstyle="secondary").pack(side="left")
        for name in PRESET_ORDER:
            txt, style, desc = SHORT_PRESET.get(name, (name, "secondary-outline", ""))
            b = ttk.Button(r2, text=txt, bootstyle=style, width=9,
                           command=lambda n=name: self.apply_preset(n))
            b.pack(side="left", padx=2)
            ToolTip(b, f"{name}\n\n{desc}")

        ttk.Label(r2, text="抖动", bootstyle="secondary").pack(side="left", padx=(14, 4))
        sp = ttk.Spinbox(r2, from_=0, to=30, textvariable=self.jitter, width=4,
                         command=self._refresh_diag)
        sp.pack(side="left")
        ttk.Label(r2, text="%", bootstyle="secondary").pack(side="left", padx=(2, 0))
        ToolTip(sp, "个体抖动\n\n按 bot 名字哈希，给参数加 ±N% 随机偏移。\n"
                    "让同档位 bot 手感不一致。0 = 关闭。")

        ttk.Label(r2, text="搜索", bootstyle="secondary").pack(side="left", padx=(14, 4))
        se = ttk.Entry(r2, textvariable=self.search, width=16)
        se.pack(side="left")
        se.bind("<KeyRelease>", lambda _e: self._filter_rows())
        ToolTip(se, "搜索参数\n\n在「瞄准/反应」页按参数名或中文名过滤。")

    def _build_notebook(self):
        self.nb = ttk.Notebook(self, bootstyle="primary")
        self.nb.pack(fill="both", expand=True, padx=14, pady=(4, 6))

        self.tab_aim = ttk.Frame(self.nb)
        self.tab_look = ttk.Frame(self.nb)
        self.tab_atk = ttk.Frame(self.nb)
        self.tab_cfg = ttk.Frame(self.nb)
        self.tab_ref = ttk.Frame(self.nb, padding=6)

        self.nb.add(self.tab_aim, text="  瞄准 / 反应  ")
        self.nb.add(self.tab_look, text="  转向参数  ")
        self.nb.add(self.tab_atk, text="  开火节奏  ")
        self.nb.add(self.tab_cfg, text="  服务器 CFG  ")
        self.nb.add(self.tab_ref, text="  参数参照  ")

        self._build_tab_aim()
        self._build_tab_look()
        self._build_tab_attack()
        self._build_tab_cfg()
        self._build_tab_ref()

    def _build_footer(self):
        ttk.Separator(self, orient="horizontal").pack(fill="x")
        foot = ttk.Frame(self, padding=(14, 8, 14, 10))
        foot.pack(fill="x")

        left = ttk.Frame(foot)
        left.pack(side="left", fill="x", expand=True)
        ttk.Label(left, textvariable=self.status, bootstyle="success").pack(anchor="w")
        ttk.Label(left, textvariable=self.diag, bootstyle="secondary",
                  font=("", 9)).pack(anchor="w", pady=(2, 0))

        right = ttk.Frame(foot)
        right.pack(side="right")
        ttk.Button(right, text="应用到 VPK", bootstyle="success", width=12,
                   command=self.save_vpk).pack(side="left", padx=4)
        ttk.Button(right, text="同步难度库", bootstyle="primary", width=11,
                   command=self.save_all_tiers).pack(side="left", padx=4)
        ttk.Button(right, text="写入 CFG", bootstyle="info", width=10,
                   command=self.save_cfg).pack(side="left", padx=4)

    # ── 可滚动标签页工具 ──
    def _make_scroll_tab(self, tab):
        bg = "#1b1f27"
        if HAS_TTKBOOTSTRAP:
            try:
                bg = self.style.colors.bg
            except Exception:
                pass
        sf = ScrollFrame(tab, bg_color=bg)
        sf.pack(fill="both", expand=True)
        self._scrolls.append(sf)
        return sf

    # ────────────── 瞄准页 ──────────────
    def _build_tab_aim(self):
        sf = self._make_scroll_tab(self.tab_aim)
        inner = sf.body

        cur = None
        section = None
        for grp, key, label, lo, hi, base, unit, desc, soften in PARAM_SPEC:
            if grp != cur:
                cur = grp
                section = Section(inner, grp)
                section.pack(fill="x", pady=(0, 10), padx=6)
            var = tk.DoubleVar(value=base)
            self._watch(var)
            row = ParamRow(section.body, label, key, var, lo, hi, desc, soften, unit)
            row.pack(fill="x", pady=3)
            self._rows[key] = row

        ttk.Label(inner,
                  text="提示：鼠标悬停 ⓘ 查看参数详细说明。方向已标注（↑ 调大更软 / ↓ 调小更软）。",
                  bootstyle="secondary", font=("", 9)).pack(anchor="w", padx=14, pady=(0, 12))

    # ────────────── 转向页 ──────────────
    def _build_tab_look(self):
        sf = self._make_scroll_tab(self.tab_look)
        inner = sf.body

        sec = Section(inner, "每档位转向参数",
                      "这 6 个值决定枪口移动的「弹簧-阻尼」手感。\n"
                      "Accel=加速度上限，Stiffness=刚度(越大越硬)，Damping=阻尼(越大越肉)。")
        sec.pack(fill="x", pady=(0, 10), padx=6)

        grid = ttk.Frame(sec.body)
        grid.pack(fill="x")

        ttk.Label(grid, text="档位", width=13, bootstyle="primary").grid(
            row=0, column=0, sticky="w", pady=2)
        look_short = ["平时加速度", "平时刚度", "平时阻尼",
                      "交火加速度", "交火刚度", "交火阻尼"]
        for c, (k, nm, lo, hi, d) in enumerate(LOOK_SPEC):
            ttk.Label(grid, text=look_short[c], bootstyle="primary",
                      font=("", 9)).grid(row=0, column=c + 1, padx=3, pady=(0, 6))

        for ri, tier in enumerate(TIERS):
            ttk.Label(grid, text=tier, width=13).grid(row=ri + 1, column=0, sticky="w", pady=2)
            self._look_vars[tier] = []
            for ci, (k, nm, lo, hi, d) in enumerate(LOOK_SPEC):
                v = tk.DoubleVar(value=0.0)
                self._watch(v)
                self._look_vars[tier].append(v)
                e = ttk.Entry(grid, textvariable=v, width=9, justify="center")
                e.grid(row=ri + 1, column=ci + 1, padx=3, pady=2)
                e.bind("<FocusOut>", lambda _e, vv=v, a=lo, b=hi: self._clamp_var(vv, a, b))
                ToolTip(e, f"{tier} · {nm}\n\n{d}\n\n建议范围 {lo:g} ~ {hi:g}")

        doc = Section(inner, "参数含义")
        doc.pack(fill="x", pady=(0, 10), padx=6)
        for k, nm, lo, hi, d in LOOK_SPEC:
            f = ttk.Frame(doc.body)
            f.pack(fill="x", pady=4, anchor="w")
            ttk.Label(f, text=f"▸ {nm}", bootstyle="primary",
                      font=("", 10, "bold")).pack(anchor="w")
            ttk.Label(f, text=f"    {k}   建议 {lo:g} ~ {hi:g}\n    {d}",
                      bootstyle="secondary", justify="left",
                      wraplength=860).pack(anchor="w")

    # ────────────── 开火页 ──────────────
    def _build_tab_attack(self):
        sf = self._make_scroll_tab(self.tab_atk)
        inner = sf.body

        sec = Section(inner, "开火节奏",
                      "cadence 调大 = 射速慢有顿挫；cooldown 调大 = 打完一轮停更久。\n"
                      "这两项能明显减轻「扫射全中头」的感觉。")
        sec.pack(fill="x", pady=(0, 10), padx=6)

        grid = ttk.Frame(sec.body)
        grid.pack(fill="x")

        ttk.Label(grid, text="武器", width=10, bootstyle="primary").grid(
            row=0, column=0, sticky="w", pady=(0, 6))
        for c, (fkey, fname, fdesc) in enumerate(ATTACK_FIELDS):
            ttk.Label(grid, text=fname, bootstyle="primary", font=("", 9),
                      wraplength=80, justify="center").grid(
                row=0, column=c + 1, padx=3, pady=(0, 6))

        for ri, rname in enumerate(ATTACK_ROWS):
            vars_ = [tk.DoubleVar(value=0.0) for _ in range(5)]
            for v in vars_:
                self._watch(v)
            self._atk_vars[ri] = vars_
            row = AttackRow(grid, rname, vars_, ATTACK_FIELDS)
            row.grid(row=ri + 1, column=0, columnspan=6, sticky="w", pady=2)
            self._atk_rows.append(row)

        doc = Section(inner, "字段说明")
        doc.pack(fill="x", pady=(0, 10), padx=6)
        for fkey, fname, fdesc in ATTACK_FIELDS:
            ttk.Label(doc.body, text=f"▸ {fname}   ({fkey})\n    {fdesc}",
                      justify="left", bootstyle="secondary",
                      wraplength=860).pack(anchor="w", pady=4)

    # ────────────── CFG 页 ──────────────
    def _build_tab_cfg(self):
        sf = self._make_scroll_tab(self.tab_cfg)
        inner = sf.body

        sec = Section(inner, "服务器 cvar",
                      "这些写进 cfg 文件，控制感知与移动能力。\n"
                      "和 VPK 里的瞄准参数是两个层面，建议两边一起调。")
        sec.pack(fill="x", pady=(0, 10), padx=6)

        for key, label, lo, hi, unit, desc in CFG_FIELDS:
            f = ttk.Frame(sec.body)
            f.pack(fill="x", pady=4)
            ttk.Label(f, text=label, width=15, anchor="w").pack(side="left")
            v = tk.DoubleVar(value=0)
            self._watch(v)
            self._cfg_vars[key] = v
            ttk.Scale(f, from_=lo, to=hi, variable=v, orient="horizontal",
                      length=250, bootstyle="primary").pack(side="left", padx=(0, 8))
            e = ttk.Entry(f, textvariable=v, width=11, justify="right")
            e.pack(side="left", padx=(0, 6))
            e.bind("<FocusOut>", lambda _e, vv=v, a=lo, b=hi: self._clamp_var(vv, a, b))
            ttk.Label(f, text=unit, width=5, bootstyle="secondary").pack(side="left")
            icon = ttk.Label(f, text="ⓘ", bootstyle="info", cursor="hand2")
            icon.pack(side="left", padx=6)
            ToolTip(icon, f"{label}  ({key})\n\n{desc}")

        info = Section(inner, "写入目标")
        info.pack(fill="x", pady=(0, 10), padx=6)
        ttk.Label(info.body,
                  text="会同时修改以下三个文件，各留一份 .tuner.bak 备份：\n"
                       f"    {os.path.join(CFG_DIR, 'my_bot_normal_config.cfg')}\n"
                       f"    {os.path.join(CFG_DIR, 'my_bot_rush_config.cfg')}\n"
                       f"    {os.path.join(CFG_DIR, 'my_bot_ffa_config.cfg')}",
                  justify="left", bootstyle="secondary").pack(anchor="w")

    # ────────────── 参照表 ──────────────
    def _build_tab_ref(self):
        sec = Section(self.tab_ref, "参数参照表",
                      "原版数值 → 推荐范围。按症状查表，比逐个试快得多。")
        sec.pack(fill="both", expand=True)

        cols = ("症状", "参数", "原版", "推荐", "方向")
        tv = ttk.Treeview(sec.body, columns=cols, show="headings", height=18,
                          bootstyle="primary")
        for c, w in zip(cols, (190, 300, 80, 110, 80)):
            tv.heading(c, text=c)
            tv.column(c, width=w, anchor="w")
        vs = ttk.Scrollbar(sec.body, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=vs.set)
        tv.pack(side="left", fill="both", expand=True)
        vs.pack(side="right", fill="y")

        if HAS_TTKBOOTSTRAP:
            try:
                tv.tag_configure("alt", background=self.style.colors.dark)
            except Exception:
                pass
        for i, row in enumerate(REF_TABLE):
            tv.insert("", "end", values=row, tags=("alt",) if i % 2 else ())

    # ══════════════════ 逻辑 ══════════════════
    def _watch(self, var):
        """标记为已修改"""
        try:
            var.trace_add("write", lambda *a: self._mark_dirty())
        except Exception:
            pass

    def _mark_dirty(self):
        self._dirty = True

    @staticmethod
    def _clamp_var(var, lo, hi):
        try:
            v = float(var.get())
        except (tk.TclError, ValueError):
            v = lo
        var.set(round(max(lo, min(hi, v)), 6))

    def _on_theme(self, _e=None):
        if not HAS_TTKBOOTSTRAP:
            return
        try:
            self.style.theme_use(self.theme_name.get())
            bg = self.style.colors.bg
            for sf in self._scrolls:
                sf.set_bg(bg)
        except Exception:
            pass

    def browse(self):
        p = filedialog.askopenfilename(
            title="选择 botprofile.vpk",
            filetypes=[("VPK 文件", "*.vpk"), ("所有文件", "*.*")])
        if p:
            self.vpk_path.set(p)
            self.load()

    def _load_silent(self):
        try:
            self.load(quiet=True)
        except Exception:
            pass

    def reload(self):
        """丢弃当前改动，重新从文件读取"""
        if self._dirty:
            if not messagebox.askyesno("重载", "会丢弃当前未保存的改动，继续？"):
                return
        self.load()
        self._dirty = False

    def load(self, quiet=False):
        p = self.vpk_path.get()
        try:
            text, info = botcore.read_vpk(p)
        except Exception as e:
            if not quiet:
                messagebox.showerror("载入失败", f"{p}\n\n{e}")
            self.status.set("载入失败 · 请检查路径")
            return
        self.text = text

        cur = botcore.read_current(text)
        for k, row in self._rows.items():
            if k in cur:
                row.set(cur[k])

        atk = botcore.read_attack(text)
        for i, vals in atk.items():
            if i in self._atk_vars:
                for j in range(min(5, len(vals))):
                    self._atk_vars[i][j].set(vals[j])

        lt = botcore.read_bot_tier(text)
        for tier in TIERS:
            if tier in lt:
                for j, v in enumerate(lt[tier]):
                    if j < len(self._look_vars[tier]):
                        self._look_vars[tier][j].set(v)

        cp = os.path.join(CFG_DIR, "my_bot_normal_config.cfg")
        if os.path.exists(cp):
            t = open(cp, "rb").read().decode("utf-8", "surrogateescape")

            def g(pat, dv=0.0):
                m = re.search(pat, t)
                return float(m.group(1)) if m else dv
            vals = {
                "bot_difficulty": g(r"^\s*bot_difficulty\s+(\d+)", 5),
                "vision": g(r"^\s*bot_max_vision_distance_override\s+([\d.]+)", 30000),
                "spring": g(r"^\s*nav_smooth_spring_yaw_rotation_speed\s+([\d.]+)", 999999),
                "spring_th": g(r"^\s*nav_smooth_spring_yaw_threshold\s+([\d.]+)", 359),
                "dot": g(r"^\s*nav_potentially_visible_dot_tolerance\s+(-?[\d.]+)", -1),
                "jump": g(r"^\s*sv_jump_spam_penalty_time\s+([\d.]+)", 0),
                "stam": g(r"^\s*sv_staminajumpcost\s+([\d.]+)", 0),
                "duck": g(r"^\s*sv_timebetweenducks\s+([\d.]+)", 0),
            }
            for k, v in vals.items():
                if k in self._cfg_vars:
                    self._cfg_vars[k].set(v)

        self._dirty = False
        self.status.set(f"已载入 · {os.path.basename(p)} · 数据 {info['text_len']:,} 字节")
        self._refresh_diag()

    def _filter_rows(self):
        kw = self.search.get().strip().lower()
        for key, row in self._rows.items():
            show = (not kw) or (kw in key.lower()) or (kw in row.label_text.lower())
            if show:
                row.pack(fill="x", pady=3)
            else:
                row.pack_forget()

    def apply_preset(self, name):
        if name in PRESETS_DEFAULT:
            for k, v in PRESETS_DEFAULT[name].items():
                if k in self._rows:
                    self._rows[k].set(v)
        if name in PRESETS_LOOK:
            for tier, vals in PRESETS_LOOK[name].items():
                if tier in self._look_vars:
                    for j, v in enumerate(vals):
                        if j < len(self._look_vars[tier]):
                            self._look_vars[tier][j].set(v)
        if name in CFG_BASELINE:
            for k, v in CFG_BASELINE[name].items():
                if k in self._cfg_vars:
                    self._cfg_vars[k].set(v)
        self._refresh_diag()
        self.status.set(f"已套用预设 · {name} · 记得点右下角保存按钮")

    def _refresh_diag(self):
        try:
            rt = self._rows["reaction_time"].get()
            tol = self._rows["aim_ready_angle_tolerance"].get()
            sp = self._cfg_vars["spring"].get()
        except Exception:
            return

        def mark(val, soft_threshold, hard_threshold, bigger_is_softer):
            if bigger_is_softer:
                return "软" if val >= soft_threshold else ("中" if val >= hard_threshold else "硬")
            return "软" if val <= soft_threshold else ("中" if val <= hard_threshold else "硬")

        self.diag.set(
            f"快速诊断 │ 反应 {rt:.2f}s [{mark(rt, 0.4, 0.15, True)}]   "
            f"对准容差 {tol:.1f}° [{mark(tol, 6, 2, True)}]   "
            f"弹簧速度 {sp:.0f} [{mark(sp, 400, 2000, False)}]"
        )

    # ── 保存 ──
    def _build_text(self):
        vals = {k: row.get() for k, row in self._rows.items()}
        t = botcore.apply_default(self.text, vals)
        atk = {i: self._atk_rows[i].get_values() for i in range(len(self._atk_rows))}
        t = botcore.apply_attack(t, atk)
        lt = {tier: [v.get() for v in vs] for tier, vs in self._look_vars.items()}
        t = botcore.apply_bots(t, lt, self.jitter.get())
        return t

    def _backup(self, path):
        bak = path + ".tuner.bak"
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
        return bak

    def save_vpk(self):
        try:
            if not self.text:
                messagebox.showwarning("提示", "尚未载入 VPK，无法保存")
                return
            t = self._build_text()
            src = self.vpk_path.get()
            self._backup(src)
            n = botcore.write_vpk(src, src, t)
            self.text = t
            self._dirty = False
            self.status.set(f"已写入 {os.path.basename(src)} · {n:,} 字节 · 已备份 .tuner.bak")
        except Exception:
            messagebox.showerror("保存失败", traceback.format_exc())

    def save_all_tiers(self):
        try:
            if not self.text:
                messagebox.showwarning("提示", "尚未载入 VPK，无法保存")
                return
            t = self._build_text()
            done = []
            for d in ("High", "Medium", "Low"):
                p = os.path.join(OVR_DIR, d, "botprofile.vpk")
                if os.path.exists(p):
                    self._backup(p)
                    botcore.write_vpk(self.vpk_path.get(), p, t)
                    done.append(d)
            self._dirty = False
            self.status.set("已同步难度库 · " + (", ".join(done) if done else "未找到 High/Medium/Low"))
        except Exception:
            messagebox.showerror("保存失败", traceback.format_exc())

    def save_cfg(self):
        try:
            v = {k: var.get() for k, var in self._cfg_vars.items()}
            total = 0
            hit = []
            for fn in ("my_bot_normal_config.cfg", "my_bot_rush_config.cfg",
                       "my_bot_ffa_config.cfg"):
                p = os.path.join(CFG_DIR, fn)
                if os.path.exists(p):
                    self._backup(p)
                    total += patch_cfg(p, v)
                    hit.append(fn)
            self._dirty = False
            self.status.set(f"已写入 CFG · {len(hit)} 个文件 · {total} 处修改"
                            if hit else "未找到 cfg 文件，请确认路径")
        except Exception:
            messagebox.showerror("保存失败", traceback.format_exc())

    def restore(self):
        p = self.vpk_path.get()
        for cand in (p + ".orig.bak", p + ".bak", p + ".tuner.bak"):
            if os.path.exists(cand):
                if messagebox.askyesno("还原备份",
                                       f"用 {os.path.basename(cand)} 覆盖当前 VPK？"):
                    shutil.copy2(cand, p)
                    self.load()
                    self.status.set(f"已还原 · {os.path.basename(cand)}")
                return
        messagebox.showinfo("还原", "找不到任何备份文件")

    # ── 配置导入导出 ──
    def _snapshot(self):
        return {
            "version": APP_VERSION,
            "params": {k: row.get() for k, row in self._rows.items()},
            "look": {t: [v.get() for v in vs] for t, vs in self._look_vars.items()},
            "attack": {str(i): list(self._atk_rows[i].get_values())
                       for i in range(len(self._atk_rows))},
            "cfg": {k: v.get() for k, v in self._cfg_vars.items()},
            "jitter": self.jitter.get(),
        }

    def export_config(self):
        try:
            p = filedialog.asksaveasfilename(
                title="导出配置", defaultextension=".json",
                filetypes=[("JSON 配置", "*.json")],
                initialfile="bot-tuner-preset.json")
            if not p:
                return
            with open(p, "w", encoding="utf-8") as f:
                json.dump(self._snapshot(), f, ensure_ascii=False, indent=2)
            self.status.set(f"已导出配置 · {os.path.basename(p)}")
        except Exception:
            messagebox.showerror("导出失败", traceback.format_exc())

    def import_config(self):
        try:
            p = filedialog.askopenfilename(
                title="导入配置", filetypes=[("JSON 配置", "*.json"), ("所有文件", "*.*")])
            if not p:
                return
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            for k, v in d.get("params", {}).items():
                if k in self._rows:
                    self._rows[k].set(v)
            for t, vals in d.get("look", {}).items():
                if t in self._look_vars:
                    for j, v in enumerate(vals):
                        if j < len(self._look_vars[t]):
                            self._look_vars[t][j].set(v)
            for i, vals in d.get("attack", {}).items():
                idx = int(i)
                if idx in self._atk_vars:
                    for j, v in enumerate(vals[:5]):
                        self._atk_vars[idx][j].set(v)
            for k, v in d.get("cfg", {}).items():
                if k in self._cfg_vars:
                    self._cfg_vars[k].set(v)
            if "jitter" in d:
                self.jitter.set(int(d["jitter"]))
            self._dirty = True
            self._refresh_diag()
            self.status.set(f"已导入配置 · {os.path.basename(p)} · 记得保存")
        except Exception:
            messagebox.showerror("导入失败", traceback.format_exc())

    def _on_close(self):
        if self._dirty:
            r = messagebox.askyesnocancel("退出", "有未保存的改动，仍要退出吗？")
            if r is None or r is False:
                return
        self.destroy()


# ── 参照表数据 ──
REF_TABLE = [
    ("提前枪 / 透视感", "reaction_time", "0.02", "0.5 ~ 0.8", "调大"),
    ("提前枪 / 透视感", "bot_max_vision_distance_override", "30000", "2200", "调小"),
    ("提前枪 / 透视感", "nav_potentially_visible_dot_tolerance", "-1", "0.7", "调大"),
    ("提前枪 / 透视感", "nav_max_view_distance", "30000", "2200", "调小"),
    ("不马枪 / 永远命中", "aim_ready_angle_tolerance", "0.1", "8 ~ 20", "调大"),
    ("不马枪 / 永远命中", "aim_punch_angle_reaction_chance", "1.0", "0.05 ~ 0.3", "调小"),
    ("不马枪 / 永远命中", "aim_max_duration", "0.05", "0.8 ~ 1.4", "调大"),
    ("不马枪 / 永远命中", "aim_max_duration_deviation", "0.0", "0.6", "调大"),
    ("180° 瞬秒", "nav_smooth_spring_yaw_rotation_speed", "999999", "260", "调小"),
    ("180° 瞬秒", "nav_smooth_spring_yaw_threshold", "359", "90", "调小"),
    ("180° 瞬秒", "aim_target_acquisition_angle_penalty", "0.0", "0.02 ~ 0.045", "调大"),
    ("180° 瞬秒", "aim_target_acquisition_angle_tolerance", "0.0", "16", "调大"),
    ("180° 瞬秒", "LookAngleMaxAccelAttacking", "9000", "1500 ~ 2500", "调小"),
    ("跳射锁头 / 跑打爆头", "sv_jump_spam_penalty_time", "0", "1.2", "调大"),
    ("跳射锁头 / 跑打爆头", "sv_staminajumpcost", "0", "0.25", "调大"),
    ("跳射锁头 / 跑打爆头", "sv_timebetweenducks", "0", "0.6", "调大"),
    ("跳射锁头 / 跑打爆头", "weapon_accuracy_nospread", "1", "0", "调小"),
    ("跟枪太死 / 粘头", "aim_target_tracking_lerp_time", "0.01", "0.4 ~ 0.7", "调大"),
    ("跟枪太死 / 粘头", "aim_target_tracking_angle_lerp_bias", "0.05", "0.85", "调大"),
    ("跟枪太死 / 粘头", "aim_new_target_angle_tolerance", "30.0", "2 ~ 5", "调小"),
    ("整体还是太强", "bot_difficulty", "5", "1 或 0", "调小"),
    ("整体还是太强", "LookAngleMaxAccelNormal", "9000", "1300 ~ 2000", "调小"),
    ("整体还是太强", "LookAngleDampingAttacking", "90", "110 ~ 130", "调大"),
]


def _enable_dpi_awareness():
    if sys.platform != "win32":
        return
    try:
        from ctypes import windll
        try:
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def main():
    _enable_dpi_awareness()
    theme = "nord-dark"
    start_tab = 0
    for i, a in enumerate(sys.argv):
        if a == "--theme" and i + 1 < len(sys.argv):
            theme = sys.argv[i + 1]
        if a == "--tab" and i + 1 < len(sys.argv):
            try:
                start_tab = int(sys.argv[i + 1])
            except ValueError:
                start_tab = 0
    try:
        app = BotTunerApp(theme=theme)
        if 0 <= start_tab < len(app.nb.tabs()):
            app.nb.select(start_tab)
        app.mainloop()
    except Exception:
        log = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "crash.log")
        try:
            with open(log, "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        except Exception:
            pass
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("启动失败",
                                 f"详细错误已写入:\n{log}\n\n{traceback.format_exc()[:800]}")
            root.destroy()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    main()
