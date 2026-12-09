# -*- coding: utf-8 -*-
"""
可复用 UI 组件
==============

ScrollFrame  带垂直滚动条的容器（解决内容超出看不见的问题）
ToolTip      悬浮提示
Section      卡片式分组
ParamRow     参数行
AttackRow    开火节奏行
"""
import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class ScrollFrame(ttk.Frame):
    """垂直滚动容器

    用法：
        sf = ScrollFrame(parent, bg_color=style.colors.bg)
        sf.pack(fill="both", expand=True)
        ... 往 sf.body 里放控件 ...

    说明：
        - body 宽度自动跟随可视区，避免横向被裁切
        - 滚轮只在鼠标位于本容器内时生效，不会干扰其他控件
    """

    def __init__(self, master, bg_color="#1b1f27", **kw):
        super().__init__(master, **kw)
        self._bg = bg_color
        self.canvas = tk.Canvas(self, highlightthickness=0, bg=bg_color, bd=0)
        self.vbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.vbar.pack(side="right", fill="y")

        self.body = ttk.Frame(self.canvas)
        self._win = self.canvas.create_window((0, 0), window=self.body, anchor="nw")

        self.body.bind("<Configure>", self._on_body_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<MouseWheel>", self._on_wheel)
        self.body.bind("<MouseWheel>", self._on_wheel)

        # 鼠标离开时解除内层控件上的滚轮绑定
        self.canvas.bind("<Enter>", self._bind_children_wheel)
        self.canvas.bind("<Leave>", self._unbind_children_wheel)

    # ── 布局 ──
    def _on_body_configure(self, _e=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, e):
        # 让内容宽度跟随可视区，避免出现"只能横向拉窗口"的情况
        self.canvas.itemconfigure(self._win, width=e.width)

    # ── 滚轮 ──
    def _on_wheel(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def _bind_children_wheel(self, _e=None):
        def walk(w):
            for c in w.winfo_children():
                c.bind("<MouseWheel>", self._on_wheel, add="+")
                walk(c)
        walk(self.body)

    def _unbind_children_wheel(self, _e=None):
        def walk(w):
            for c in w.winfo_children():
                c.unbind("<MouseWheel>")
                walk(c)
        walk(self.body)

    def set_bg(self, color):
        self._bg = color
        self.canvas.configure(bg=color)


class ToolTip:
    """鼠标悬停显示提示气泡"""

    def __init__(self, widget, text, delay=350, wraplength=460):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.wraplength = wraplength
        self._after_id = None
        self._tip = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _e=None):
        self._cancel()
        self._after_id = self.widget.after(self.delay, self._show)

    def _cancel(self):
        if self._after_id:
            self.widget.after_cancel(self._after_id)
            self._after_id = None

    def _show(self):
        if self._tip or not self.text:
            return
        x = self.widget.winfo_rootx() + 14
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self._tip = tk.Toplevel(self.widget)
        self._tip.wm_overrideredirect(True)
        self._tip.wm_geometry(f"+{x}+{y}")
        try:
            self._tip.attributes("-topmost", True)
        except Exception:
            pass
        frame = ttk.Frame(self._tip, bootstyle="dark")
        frame.pack()
        ttk.Label(
            frame, text=self.text, bootstyle="inverse-dark",
            justify="left", wraplength=self.wraplength, padding=(10, 8),
        ).pack()

    def _hide(self, _e=None):
        self._cancel()
        if self._tip:
            try:
                self._tip.destroy()
            except Exception:
                pass
            self._tip = None

    def update_text(self, text):
        self.text = text


class Section(ttk.Labelframe):
    """带标题的分组卡片"""

    def __init__(self, master, title, subtitle=None, **kw):
        super().__init__(master, text=f"  {title}  ", bootstyle="primary", **kw)
        self.body = ttk.Frame(self, padding=(14, 10))
        self.body.pack(fill="both", expand=True)
        self.subtitle_label = None
        if subtitle:
            # 固定换行宽度：窗口最窄 980px，减去边框和滚动条约 820px 安全
            self.subtitle_label = ttk.Label(
                self.body, text=subtitle, bootstyle="secondary",
                font=("", 9), justify="left", anchor="w", wraplength=0,
            )
            self.subtitle_label.pack(fill="x", pady=(0, 10))


class ParamRow(ttk.Frame):
    """一个参数：名称 | 滑块 | 数值 | 单位 | 软硬徽标 | 说明"""

    def __init__(self, master, label, key, var, lo, hi, desc, soften, unit="", **kw):
        super().__init__(master, **kw)
        self.var = var
        self.key = key
        self.label_text = label
        self.lo, self.hi = lo, hi

        # 名称（保存引用，供搜索过滤使用）
        self.name_label = ttk.Label(self, text=label, width=20, anchor="w")
        self.name_label.grid(row=0, column=0, sticky="w", padx=(0, 8))

        self.scale = ttk.Scale(
            self, from_=lo, to=hi, variable=var, orient="horizontal",
            length=280, bootstyle="primary",
        )
        self.scale.grid(row=0, column=1, sticky="ew", padx=(0, 8))

        # 数值输入：绑一个带校验的回调，避免输入字母导致异常
        self.entry = ttk.Entry(self, textvariable=var, width=11, justify="right")
        self.entry.grid(row=0, column=2, padx=(0, 6))
        self.entry.bind("<FocusOut>", self._clamp)

        ttk.Label(self, text=unit, width=4, bootstyle="secondary").grid(
            row=0, column=3, sticky="w", padx=(0, 8))

        badge_text = "↑ 调大更软" if soften == "up" else "↓ 调小更软"
        badge_style = "success-inverse" if soften == "up" else "warning-inverse"
        ttk.Label(self, text=badge_text, bootstyle=badge_style,
                  padding=(6, 2), font=("", 8)).grid(row=0, column=4, padx=(0, 8))

        icon = ttk.Label(self, text="ⓘ", bootstyle="info", cursor="hand2")
        icon.grid(row=0, column=5)
        self.tip = ToolTip(icon, f"{label}  ({key})\n\n{desc}")
        ToolTip(self.entry, f"{label}\n\n{desc}")

        self.columnconfigure(1, weight=1)

    def _clamp(self, _e=None):
        """失焦时把越界或非数字的值夹回合法区间"""
        try:
            v = float(self.var.get())
        except (tk.TclError, ValueError):
            v = self.lo
        v = max(self.lo, min(self.hi, v))
        self.var.set(round(v, 6))

    def set(self, value):
        try:
            self.var.set(float(value))
        except (tk.TclError, ValueError):
            pass

    def get(self):
        try:
            v = float(self.var.get())
        except (tk.TclError, ValueError):
            return self.lo
        return max(self.lo, min(self.hi, v))


class AttackRow(ttk.Frame):
    """开火节奏一行：武器名 + 5 个输入框"""

    def __init__(self, master, name, vars_, fields, **kw):
        super().__init__(master, **kw)
        self.name_label = ttk.Label(self, text=name, width=10, anchor="w")
        self.name_label.grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.vars = vars_
        self.entries = []
        for i, (v, (fkey, fname, fdesc)) in enumerate(zip(vars_, fields)):
            e = ttk.Entry(self, textvariable=v, width=9, justify="center")
            e.grid(row=0, column=i + 1, padx=4)
            e.bind("<FocusOut>", lambda _e, vv=v: self._clamp(vv))
            ToolTip(e, f"{name} · {fname}\n\n{fdesc}")
            self.entries.append(e)

    @staticmethod
    def _clamp(v):
        try:
            float(v.get())
        except (tk.TclError, ValueError):
            v.set(-1.0)

    def get_values(self):
        out = []
        for v in self.vars:
            try:
                out.append(float(v.get()))
            except (tk.TclError, ValueError):
                out.append(-1.0)
        return tuple(out)


def make_button_group(parent, specs):
    """specs: [(text, bootstyle, command)]"""
    btns = []
    for text, style, cmd in specs:
        b = ttk.Button(parent, text=text, bootstyle=style, command=cmd)
        b.pack(side="left", padx=(0, 8))
        btns.append(b)
    return btns
