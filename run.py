# -*- coding: utf-8 -*-
"""
CS2-Adjust for BOT-Improve —— 启动入口
======================================

用法：
    python run.py
    python run.py --theme dracula-dark

Author : TobyLee
"""
import os
import sys

# 把 src 加入模块搜索路径
_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_HERE, "src")
for p in (_SRC, _HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from bottuner import main

if __name__ == "__main__":
    main()
