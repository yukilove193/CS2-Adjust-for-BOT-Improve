# -*- coding: utf-8 -*-
"""
botprofile 读写核心
===================

这个 VPK 是非标准布局，实测结构（逐字节核对过）：

    0x000..0x01C   header 28 字节
                  [0:4]   sig  = 0x55AA1234
                  [4:8]   ver  = 2
                  [8:12]  treeSize
                  [12:16] archiveIndex  (实际等于 数据起点 + 数据长度)
                  [16:28] 保留
    0x01C          directory tree  "kv3\\0<dir>\\0<name>\\0<crc><preload><offset><term>..."
    0x14E(334)     数据区起点，紧跟 3 字节 \\0，然后是一份 kv3 文本

关键：目录树里 bt_config.kv3(preload=16386) 和 db/botprofile.kv3(preload=0)
两个条目的 offset 都指向同一位置 334，也就是说 bt_config 只是
botprofile.kv3 的前 16386 字节。所以 default 段改一处 = 两个都生效。
"""

import struct
import zlib
import re
import os

DATA0 = 334
BOT_LEN = 425581
SIG = 0x55AA1234

# ---- 目录树条目字段位置（在原包里定位，不硬编码） ----

def parse_tree(raw):
    """返回 {name: (field_offset_abs, crc, preload, offset, term)}"""
    entry = {}
    i = raw.find(b"botprofile\x00")
    if i > 0:
        f = i + len(b"botprofile\x00")
        crc, pre, off, term = struct.unpack_from("<IHIH", raw, f)
        entry["botprofile"] = (f, crc, pre, off, term)
    j = raw.find(b"bt_config\x00")
    if j > 0:
        f = j + len(b"bt_config\x00")
        crc, pre, off, term = struct.unpack_from("<IHIH", raw, f)
        entry["bt_config"] = (f, crc, pre, off, term)
    return entry


def read_vpk(path):
    """读出 kv3 文本"""
    raw = open(path, "rb").read()
    sig, ver, tsize, arch = struct.unpack_from("<IIII", raw, 0)
    if sig != SIG:
        raise ValueError("不是 VPK 文件（签名不符）")
    ent = parse_tree(raw)
    if "botprofile" not in ent:
        raise ValueError("找不到 botprofile 条目")
    pos = raw.find(b"<!-- kv3")
    if pos < 0:
        raise ValueError("找不到 kv3 数据")
    start = pos - 3
    # 数据区 = start .. 文件尾。但尾部混有二进制垃圾（原包 385 字节），
    # 必须先切出纯文本部分，二进制尾巴要原样保留否则 vpk 会损坏。
    body = raw[start:]
    cut = len(body)
    try:
        body.decode("utf-8")
    except UnicodeDecodeError as e:
        cut = e.start
    text_bytes = body[:cut]
    tail = body[cut:]
    return (text_bytes.decode("utf-8"),
            {"start": start, "text_len": len(text_bytes), "tail": tail})


def write_vpk(src_path, dst_path, new_text):
    """按原布局重写：替换文本部分，二进制尾巴原样接回"""
    raw = bytearray(open(src_path, "rb").read())
    ent = parse_tree(bytes(raw))
    if "botprofile" not in ent:
        raise ValueError("找不到 botprofile 条目")

    pos = bytes(raw).find(b"<!-- kv3")
    start = pos - 3
    body = bytes(raw)[start:]
    cut = len(body)
    try:
        body.decode("utf-8")
    except UnicodeDecodeError as e:
        cut = e.start
    tail = body[cut:]

    blob = new_text.encode("utf-8") + tail
    out = bytearray(bytes(raw)[:start])
    f = ent["botprofile"][0]
    struct.pack_into("<I", out, f, zlib.crc32(blob) & 0xFFFFFFFF)
    if "bt_config" in ent:
        f2 = ent["bt_config"][0]
        struct.pack_into("<I", out, f2, zlib.crc32(blob[:16386]) & 0xFFFFFFFF)
    out += blob
    struct.pack_into("<I", out, 0x0C, start + len(blob))
    open(dst_path, "wb").write(bytes(out))
    return len(out)


# ---------------- 参数表 ----------------

KEYS_LOOK = [
    "LookAngleMaxAccelNormal",
    "LookAngleStiffnessNormal",
    "LookAngleDampingNormal",
    "LookAngleMaxAccelAttacking",
    "LookAngleStiffnessAttacking",
    "LookAngleDampingAttacking",
]

TIERS = ["ProTop", "ProSteady", "ProFast", "ProPrecise", "ProSlow",
         "RankRifler", "RankDuelist", "RankOthers"]

BLK = re.compile(
    r'(?m)^([A-Za-z+]+)Personality[ \t]+"([^"]*)"[^\n]*$\n(.*?)^End[ \t]*$',
    re.S)


def apply_default(text, values):
    """values: {key: number}  只改 default 段里同名键"""
    def rep(m):
        k = m.group(2)
        if k in values:
            v = values[k]
            s = f"{float(v):g}"
            return f"{m.group(1)}{k}{m.group(3)}{s}{m.group(5)}"
        return m.group(0)
    return re.sub(
        r'(?m)^([ \t]*)([a-z_0-9]+)([ \t]*=[ \t]*)([0-9][0-9.]+)([ \t]*\r?)$',
        rep, text)


def apply_attack(text, rows):
    """rows: {index: (dur, durdev, cadence, cd, cddev)} 0=knife..5=sniper"""
    pat = re.compile(
        r'\[[ \t]*-?[0-9.]+[ \t]*,[ \t]*-?[0-9.]+[ \t]*,[ \t]*-?[0-9.]+[ \t]*,[ \t]*-?[0-9.]+[ \t]*,[ \t]*-?[0-9.]+[ \t]*\]')
    idx = [0]

    def rep(m):
        i = idx[0]
        idx[0] += 1
        if i in rows:
            return "[ " + ", ".join(f"{x:.2f}" for x in rows[i]) + " ]"
        return m.group(0)
    return pat.sub(rep, text)


def apply_bots(text, tier_values, jitter_pct=0.0):
    """tier_values: {tier: [6 个数]}；jitter_pct 按名字哈希抖动"""
    def jit(name, i):
        if jitter_pct <= 0:
            return 1.0
        h = 0
        for ch in name:
            h = (h * 131 + ord(ch)) & 0xFFFFFFFF
        span = int(jitter_pct * 2)
        return 1.0 + (((h >> (i * 5)) % (span + 1)) - jitter_pct) / 100.0

    def rep(m):
        head, name, inner = m.group(1), m.group(2), m.group(3)
        tier = head.split("+")[0]
        if tier not in tier_values:
            return m.group(0)
        vals = [round(x * jit(name, i), 1)
                for i, x in enumerate(tier_values[tier])]
        vp = re.search(r'VoicePitch\s*=\s*(\d+)', inner)
        out = [f'{head}Personality "{name}"']
        if vp:
            out.append(f"\tVoicePitch = {vp.group(1)}")
        out += [f"\t{k} = {val:.1f}" for k, val in zip(KEYS_LOOK, vals)]
        out.append("End")
        return "\n".join(out)
    return BLK.sub(rep, text)


def read_current(text):
    """从文本里读出 default 段当前值"""
    d = {}
    m = re.search(r'default\s*=\s*\{(.*?)\n\t\}', text, re.S)
    seg = m.group(1) if m else text[:4000]
    for mm in re.finditer(r'(?m)^[ \t]*([a-z_0-9]+)[ \t]*=[ \t]*([0-9][0-9.]*)',
                          seg):
        d[mm.group(1)] = float(mm.group(2))
    return d


def read_attack(text):
    pat = re.compile(
        r'\[[ \t]*(-?[0-9.]+)[ \t]*,[ \t]*(-?[0-9.]+)[ \t]*,[ \t]*(-?[0-9.]+)[ \t]*,[ \t]*(-?[0-9.]+)[ \t]*,[ \t]*(-?[0-9.]+)[ \t]*\]')
    out = {}
    for i, m in enumerate(pat.finditer(text)):
        if i < 13:
            out[i] = tuple(float(x) for x in m.groups())
    return out


def read_bot_tier(text):
    """读出每个档位第一条 bot 的 6 个值"""
    res = {}
    for m in BLK.finditer(text):
        tier = m.group(1).split("+")[0]
        if tier in res:
            continue
        vals = []
        for k in KEYS_LOOK:
            mm = re.search(rf'{k}\s*=\s*([0-9.]+)', m.group(3))
            vals.append(float(mm.group(1)) if mm else 0.0)
        res[tier] = vals
    return res
