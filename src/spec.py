# -*- coding: utf-8 -*-
"""CS2 Bot 难度调节器 —— 参数说明表"""

# 每项: (分组, key, 显示名, 最小值, 最大值, 当前基线, 单位, 说明, 越软方向)
# 越软方向: "up" 越大越软 / "down" 越小越软

PARAM_SPEC = [
    # ── 反应与锁定 ──
    ("反应 / 锁定", "reaction_time", "反应时间", 0.0, 1.0, 0.02,
     "秒", "bot 发现你之后，要等多久才开始转向你。\n"
     "人类 200~250ms。调高 = 反应迟钝，不会提前枪。", "up"),

    ("反应 / 锁定", "aim_target_acquisition_lerp_time", "首次锁定耗时", 0.0, 0.8, 0.05,
     "秒", "从看见目标到枪口指到目标身体的插值时间。\n"
     "调高 = 需要慢慢抬手，不能瞬间贴上。", "up"),

    ("反应 / 锁定", "aim_target_acquisition_lerp_time_deviation", "锁定耗时随机浮动", 0.0, 0.5, 0.05,
     "秒", "上一条的随机扰动。调高 = 有时快有时慢，更像人。", "up"),

    ("反应 / 锁定", "aim_new_target_angle_tolerance", "换目标角度容忍", 0.0, 60.0, 30.0,
     "度", "目标偏移超过这个角度就重新开始瞄准流程。\n"
     "调低 = 稍微动一下就丢失锁定，无法粘人。", "down"),

    ("反应 / 锁定", "aim_max_duration", "单次瞄准最长持续时间", 0.0, 1.5, 0.05,
     "秒", "一次瞄准动作最多持续多久，超时要重新瞄。\n"
     "调高 = 瞄准更拖沓、瞄不完。", "up"),

    ("反应 / 锁定", "aim_max_duration_deviation", "持续时间随机浮动", 0.0, 1.0, 0.0,
     "秒", "增加瞄准时长的随机性。", "up"),

    ("反应 / 锁定", "aim_punch_angle_reaction_chance", "受击补偿概率", 0.0, 1.0, 1.0,
     "几率", "中弹后立刻修正准心的概率。\n"
     "1.0 = 每次都能瞬间压住，看起来像无后座。调到 0.1~0.3 才正常。", "down"),

    # ── 大角度拉枪 ──
    ("大角度拉枪", "aim_target_acquisition_angle_penalty", "角度惩罚系数", 0.0, 0.05, 0.0,
     "每度", "偏离越大，瞄准越慢的系数。\n"
     "0 = 180° 拉枪和 5° 一样快（瞬秒）。调到 0.02 左右才正常。", "up"),

    ("大角度拉枪", "aim_target_acquisition_angle_penalty_deviation", "惩罚随机浮动", 0.0, 0.03, 0.0,
     "每度", "上一条的随机量。", "up"),

    ("大角度拉枪", "aim_target_acquisition_angle_penalty_reduction_ratio", "惩罚衰减比", 0.0, 1.0, 0.0,
     "比例", "多次瞄准后惩罚衰减的程度。0 = 不衰减，\n"
     "转身一次就要付出代价。", "up"),

    ("大角度拉枪", "aim_target_acquisition_angle_tolerance", "角度容忍阈值", 0.0, 30.0, 0.0,
     "度", "偏差小于这个角度视为「已对准」，不再修正。\n"
     "调高 = 容忍更大误差，更容易打偏（马枪感）。", "up"),

    ("大角度拉枪", "aim_target_acquisition_angle_lerp_bias", "角度插值偏置", 0.0, 1.0, 0.0,
     "比例", "大角度拉枪时的额外平滑。调高 = 拉枪更肉。", "up"),

    # ── 跟踪 ──
    ("跟踪", "aim_target_tracking_lerp_time", "跟枪插值时间", 0.0, 0.8, 0.01,
     "秒", "锁定后枪口跟随目标移动的平滑时间。\n"
     "太短 = 死死贴着对方头部（锁头）。调高 = 跟不上快移。", "up"),

    ("跟踪", "aim_target_tracking_lerp_time_deviation", "跟枪随机浮动", 0.0, 0.5, 0.05,
     "秒", "跟踪的随机抖动。", "up"),

    ("跟踪", "aim_target_tracking_focus_interval", "跟踪刷新间隔", 0.0, 0.5, 0.05,
     "秒", "多久重新计算一次落点。调高 = 跟枪有延迟感。", "up"),

    ("跟踪", "aim_target_tracking_focus_interval_deviation", "刷新间隔浮动", 0.0, 0.4, 0.02,
     "秒", "", "up"),

    ("跟踪", "aim_target_tracking_angle_lerp_bias", "跟踪插值偏置", 0.0, 1.0, 0.05,
     "比例", "调高 = 跟枪更滞后又更飘。", "up"),

    ("跟踪", "aim_ready_angle_tolerance", "对准判定容差", 0.0, 15.0, 0.1,
     "度", "**这是「不马枪」的核心**。小于这个偏差就认为瞄好了，\n"
     "直接开枪。0.1° = 像素级精度。调到 8~12 才有正常人的误差。", "up"),

    # ── 视野 / 感知 ──
    ("视野 / 感知", "look_around_awareness_yaw_range", "转头水平范围", 0.0, 180.0, 50.0,
     "度", "待机时左右看的范围。调大 = 更容易自己发现人，\n"
     "但也更容易转身时暴露。", "up"),

    ("视野 / 感知", "look_around_awareness_pitch_range", "转头俯仰范围", 0.0, 90.0, 10.0,
     "度", "上下看的范围。", "up"),

    ("视野 / 感知", "look_around_focus_interval", "转头间隔", 0.0, 1.0, 0.2,
     "秒", "多久换一次注视点。调高 = 反应更迟钝。", "up"),

    ("视野 / 感知", "look_around_focus_interval_deviation", "转头间隔浮动", 0.0, 0.8, 0.2,
     "秒", "", "up"),

    ("视野 / 感知", "look_around_lerp_time", "转头平滑时间", 0.0, 1.5, 0.3,
     "秒", "转头动作的插值时间。调高 = 转身很慢，\n"
     "给他一个 90° 侧身会看不全。", "up"),

    ("视野 / 感知", "look_around_lerp_time_deviation", "转头平滑浮动", 0.0, 1.0, 0.05,
     "秒", "", "up"),

    ("视野 / 感知", "look_around_lerp_bias", "转头偏置", 0.0, 1.0, 0.5,
     "比例", "", "up"),

    # ── 战斗姿态 ──
    ("战斗姿态", "combat_crouch_chance", "战斗中蹲下概率", 0.0, 1.0, 0.4,
     "几率", "交火时蹲下的概率。", "down"),

    ("战斗姿态", "combat_dodge_command_duration", "闪避动作时长", 0.0, 3.0, 1.2,
     "秒", "做一个闪避/横移动作要多久。调短 = 走位更灵活。", "up"),

    ("战斗姿态", "combat_dodge_command_duration_deviation", "闪避时长浮动", 0.0, 1.0, 0.2,
     "秒", "", "up"),
]

# 每个档位的 6 个 LookAngle 参数说明
LOOK_SPEC = [
    ("LookAngleMaxAccelNormal", "平时转向加速度", 0.0, 20000.0,
     "枪口朝向调整的最大角加速度。\n"
     "决定「甩枪」起步有多猛。原版 Rank=9000、ProTop=99999(无限)。\n"
     "2000~3500 才接近真人。"),
    ("LookAngleStiffnessNormal", "平时转向刚度", 0.0, 5000.0,
     "弹簧刚度：越大越「硬」，越快贴到目标角。\n"
     "原版 900~1150。调到 350~500 会明显发飘。"),
    ("LookAngleDampingNormal", "平时转向阻尼", 0.0, 300.0,
     "阻尼：越大越「肉」，越难突然停下。\n"
     "配 Accel 一起调。原版 99~100。"),
    ("LookAngleMaxAccelAttacking", "交火转向加速度", 0.0, 20000.0,
     "**最容易变成锁头的就是它**。决定多快能把准心甩到目标身上。\n"
     "原版 9000~99999。1200~2500 属于正常高手范围。"),
    ("LookAngleStiffnessAttacking", "交火转向刚度", 0.0, 5000.0,
     "交火时贴目标的「硬度」。原版 990~3000。\n"
     "调低 = 交火时枪口更容易滑过去。"),
    ("LookAngleDampingAttacking", "交火转向阻尼", 0.0, 300.0,
     "交火时转向的缓冲。调高 = 甩枪之后稳不住，\n"
     "出现过冲/回摆，很像人。"),
]

# attack 数组：5 个字段
ATTACK_FIELDS = [
    ("duration", "开火持续时长", "一次连续射击持续多久"),
    ("duration_deviation", "时长浮动", "上一条的随机量"),
    ("cadence", "射击间隔", "每发之间的间隔。调大 = 射速慢、有顿挫"),
    ("cooldown", "冷却时间", "打完一轮要停多久才重新开火"),
    ("cooldown_deviation", "冷却浮动", "上一条的随机量"),
]

ATTACK_ROWS = ["小刀", "手枪", "冲锋枪", "步枪", "霰弹枪", "狙击枪"]

# N 档预设（LookAngle 六元组）
PRESETS_LOOK = {
    "原版（锁头）": {
        "ProTop": [99999, 3000, 45, 99999, 3000, 40],
        "ProSteady": [5500, 1150, 100, 5500, 1150, 50],
        "ProFast": [7000, 700, 50, 7000, 2000, 40],
        "ProPrecise": [5500, 1150, 100, 20000, 900, 50],
        "ProSlow": [9000, 900, 99, 9000, 990, 90],
        "RankRifler": [9000, 900, 99, 9000, 990, 90],
        "RankDuelist": [9000, 900, 99, 9000, 990, 90],
        "RankOthers": [9000, 900, 99, 9000, 990, 90],
    },
    "第一轮（高手）": {
        "ProTop": [4200, 760, 78, 4200, 800, 62],
        "ProSteady": [4400, 720, 80, 4600, 780, 64],
        "ProFast": [4600, 700, 76, 4800, 800, 60],
        "ProPrecise": [4200, 740, 82, 4400, 780, 66],
        "ProSlow": [3800, 660, 86, 4000, 720, 70],
        "RankRifler": [4000, 700, 82, 4200, 760, 66],
        "RankDuelist": [4100, 700, 80, 4400, 780, 64],
        "RankOthers": [3600, 640, 88, 3800, 680, 72],
    },
    "第二轮（很软）": {
        "ProTop": [2200, 430, 105, 2300, 460, 95],
        "ProSteady": [2100, 410, 108, 2200, 440, 98],
        "ProFast": [2300, 400, 104, 2400, 450, 94],
        "ProPrecise": [2000, 420, 110, 2150, 440, 100],
        "ProSlow": [1800, 360, 115, 1900, 390, 105],
        "RankRifler": [1900, 390, 110, 2050, 420, 100],
        "RankDuelist": [1950, 390, 108, 2100, 425, 98],
        "RankOthers": [1700, 340, 118, 1800, 365, 108],
    },
    "菜鸟（很弱）": {
        "ProTop": [1300, 280, 130, 1400, 300, 120],
        "ProSteady": [1250, 270, 132, 1350, 290, 122],
        "ProFast": [1350, 265, 128, 1450, 295, 118],
        "ProPrecise": [1200, 275, 134, 1300, 290, 124],
        "ProSlow": [1000, 230, 140, 1100, 250, 130],
        "RankRifler": [1100, 250, 136, 1200, 270, 126],
        "RankDuelist": [1150, 250, 134, 1250, 275, 124],
        "RankOthers": [950, 210, 145, 1050, 230, 135],
    },
}

# default 段预设
PRESETS_DEFAULT = {
    "原版（锁头）": {
        "reaction_time": 0.02,
        "aim_ready_angle_tolerance": 0.1,
        "aim_max_duration": 0.05,
        "aim_max_duration_deviation": 0.0,
        "aim_punch_angle_reaction_chance": 1.0,
        "aim_target_acquisition_lerp_time": 0.05,
        "aim_target_tracking_lerp_time": 0.01,
        "aim_new_target_angle_tolerance": 30.0,
        "aim_target_acquisition_angle_penalty": 0.0,
    },
    "第一轮（高手）": {
        "reaction_time": 0.26,
        "aim_ready_angle_tolerance": 3.2,
        "aim_max_duration": 0.35,
        "aim_max_duration_deviation": 0.25,
        "aim_punch_angle_reaction_chance": 0.30,
        "aim_target_acquisition_lerp_time": 0.20,
        "aim_target_tracking_lerp_time": 0.10,
        "aim_new_target_angle_tolerance": 10.0,
        "aim_target_acquisition_angle_penalty": 0.0045,
    },
    "第二轮（很软）": {
        "reaction_time": 0.45,
        "aim_ready_angle_tolerance": 11.0,
        "aim_max_duration": 0.90,
        "aim_max_duration_deviation": 0.60,
        "aim_punch_angle_reaction_chance": 0.10,
        "aim_target_acquisition_lerp_time": 0.40,
        "aim_target_tracking_lerp_time": 0.45,
        "aim_new_target_angle_tolerance": 4.0,
        "aim_target_acquisition_angle_penalty": 0.022,
    },
    "菜鸟（很弱）": {
        "reaction_time": 0.65,
        "aim_ready_angle_tolerance": 20.0,
        "aim_max_duration": 1.30,
        "aim_max_duration_deviation": 0.80,
        "aim_punch_angle_reaction_chance": 0.02,
        "aim_target_acquisition_lerp_time": 0.60,
        "aim_target_tracking_lerp_time": 0.70,
        "aim_new_target_angle_tolerance": 2.0,
        "aim_target_acquisition_angle_penalty": 0.040,
    },
}

# 预设显示顺序（界面按钮从左到右）
PRESET_ORDER = ["原版（锁头）", "第一轮（高手）", "第二轮（很软）", "菜鸟（很弱）"]