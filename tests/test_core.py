# -*- coding: utf-8 -*-
"""
VPK 读写回归测试
================

验证 read_vpk / write_vpk 不会破坏文件结构。

需要一份出厂原版 VPK 作为基准样本。默认查找顺序：
  1. 环境变量 BOTPROFILE_SAMPLE
  2. D:\\cs2bot\\overrides\\botprofile.vpk.orig.bak
  3. D:\\cs2bot\\overrides\\botprofile.vpk

都找不到时跳过测试（退出码 0），不会报失败。

用法:
    python tests/test_core.py

Author: TobyLee
"""
import os
import sys

# === 修复 GitHub Actions 环境下的中文打印编码问题 ===
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
# =================================================

import struct
import zlib
import shutil
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import botcore  # noqa: E402

CANDIDATES = [
    os.environ.get("BOTPROFILE_SAMPLE", ""),
    r"D:\cs2bot\overrides\botprofile.vpk.orig.bak",
    r"D:\cs2bot\overrides\botprofile.vpk",
]


def find_sample():
    for p in CANDIDATES:
        if p and os.path.exists(p):
            return p
    return None


def main():
    src = find_sample()
    if not src:
        print("跳过：找不到基准 VPK 样本")
        print("提示：设置环境变量 BOTPROFILE_SAMPLE 指向任意 botprofile.vpk")
        return 0

    tmp = os.path.join(tempfile.gettempdir(), "tuner_test.vpk")
    shutil.copy2(src, tmp)

    orig = open(src, "rb").read()
    text, info = botcore.read_vpk(tmp)
    print(f"样本: {src}")
    print(f"  文件大小   {len(orig):,} 字节")
    print(f"  kv3 文本   {len(text.encode()):,} 字节")
    print(f"  二进制尾   {len(info['tail'])} 字节")
    print(f"  bot 条目   {len(botcore.BLK.findall(text))}")

    # ── 1. 原样写回：只允许 CRC 字段变化 ──
    n = botcore.write_vpk(tmp, tmp, text)
    rt = open(tmp, "rb").read()
    diff = [i for i in range(min(len(rt), len(orig))) if rt[i] != orig[i]]
    crc_only = all(d < 700 for d in diff)
    print(f"\n[往返写回] {n:,} 字节  长度一致={len(rt) == len(orig)}  "
          f"差异字节={len(diff)} 仅CRC={crc_only}")

    # ── 2. 改参数再写回，读出来应等于写入值 ──
    t2 = botcore.apply_default(text, {"reaction_time": 0.99,
                                     "aim_ready_angle_tolerance": 13.5})
    t2 = botcore.apply_attack(t2, {3: (0.1, 0.2, 0.3, 0.4, 0.5)})
    lts = {k: [1000, 300, 120, 1100, 320, 110] for k in botcore.TIERS}
    t2 = botcore.apply_bots(t2, lts, 12)
    botcore.write_vpk(tmp, tmp, t2)

    back, _ = botcore.read_vpk(tmp)
    cur = botcore.read_current(back)
    atk = botcore.read_attack(back).get(3)
    print(f"\n[改参数] reaction_time={cur.get('reaction_time')}  "
          f"angle_tolerance={cur.get('aim_ready_angle_tolerance')}")
    print(f"         步枪 attack={atk}")

    # ── 3. 结构完整性 ──
    raw2 = open(tmp, "rb").read()
    sig, ver, _ts, arch = struct.unpack_from("<IIII", raw2, 0)
    ent = botcore.parse_tree(raw2)
    start = raw2.find(b"<!-- kv3") - 3
    blob = raw2[start:]
    checks = {
        "签名 0x55AA1234": sig == botcore.SIG,
        "版本 = 2": ver == 2,
        "archiveIndex 指向文件尾": arch == len(raw2),
        "botprofile CRC 匹配": ent["botprofile"][1] == zlib.crc32(blob) & 0xFFFFFFFF,
        "bt_config CRC 匹配": ent["bt_config"][1] == zlib.crc32(blob[:16386]) & 0xFFFFFFFF,
        "二进制尾已保留": len(blob) > len(back.encode()),
        "默认值写入正确": abs(cur.get("reaction_time", 0) - 0.99) < 1e-6,
        "attack 写入正确": atk == (0.1, 0.2, 0.3, 0.4, 0.5),
        "bot 条目未丢失": len(botcore.BLK.findall(back)) >= 1708,
    }
    print("\n[结构校验]")
    allok = True
    for k, v in checks.items():
        print(f"  {'OK  ' if v else 'FAIL'} {k}")
        allok &= v

    os.remove(tmp)
    print("\n" + ("全部通过" if allok else "存在失败项"))
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())