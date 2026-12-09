# 参数手册

> CS2-Adjust for BOT-Improve 完整参数对照
> Author: TobyLee

分两层：

- **VPK 层** — 写在 `botprofile.kv3`，控制瞄准手感
- **CFG 层** — 写在 `cfg/*.cfg`，控制感知与移动

---

## 一、瞄准 / 反应（default 段）

这 28 个参数写在 `botprofile.kv3` 的 `default` 块里，**1708 条 bot 共用**。

### 反应与锁定

| 参数 | 原版 | 推荐 | 含义 |
|---|---|---|---|
| `reaction_time` | 0.02 | **0.5 ~ 0.8** | 发现目标到开始转向的延迟。人类 200~250ms |
| `aim_target_acquisition_lerp_time` | 0.05 | **0.35 ~ 0.6** | 首次抬手到目标身体的插值时间 |
| `aim_target_acquisition_lerp_time_deviation` | 0.05 | **0.25** | 上一条的随机浮动 |
| `aim_new_target_angle_tolerance` | 30.0 | **2 ~ 5** | 目标偏移超过此角度重新瞄准 |
| `aim_max_duration` | 0.05 | **0.8 ~ 1.4** | 单次瞄准最长持续时间 |
| `aim_max_duration_deviation` | 0.0 | **0.6** | 时长随机浮动 |
| `aim_punch_angle_reaction_chance` | 1.0 | **0.05 ~ 0.3** | 中弹后修正准心的概率，1.0 = 无后座 |

### 大角度拉枪

| 参数 | 原版 | 推荐 | 含义 |
|---|---|---|---|
| `aim_target_acquisition_angle_penalty` | 0.0 | **0.02 ~ 0.045** | 每偏离 1 度增加的延迟。0 = 180° 和 5° 一样快 |
| `aim_target_acquisition_angle_penalty_deviation` | 0.0 | **0.01** | 惩罚系数随机量 |
| `aim_target_acquisition_angle_penalty_reduction_ratio` | 0.0 | **0.85** | 多次瞄准后惩罚衰减程度 |
| `aim_target_acquisition_angle_tolerance` | 0.0 | **16** | 偏差小于此角度视为已对准 |
| `aim_target_acquisition_angle_lerp_bias` | 0.0 | **0.8** | 大角度拉枪的额外平滑 |

### 跟踪

| 参数 | 原版 | 推荐 | 含义 |
|---|---|---|---|
| `aim_target_tracking_lerp_time` | 0.01 | **0.4 ~ 0.7** | 锁定后跟随移动的平滑时间，太短 = 死贴头部 |
| `aim_target_tracking_lerp_time_deviation` | 0.05 | **0.35** | 跟踪随机抖动 |
| `aim_target_tracking_focus_interval` | 0.05 | **0.3** | 重新计算落点的间隔 |
| `aim_target_tracking_focus_interval_deviation` | 0.02 | **0.2** | 间隔浮动 |
| `aim_target_tracking_angle_lerp_bias` | 0.05 | **0.85** | 跟踪插值偏置 |
| **`aim_ready_angle_tolerance`** | **0.1** | **8 ~ 20** | **不马枪的核心**：小于此偏差就开火。0.1° 在 1000 单位距离只有 ±1.7 单位偏移 |

### 视野行为

| 参数 | 原版 | 推荐 | 含义 |
|---|---|---|---|
| `look_around_awareness_yaw_range` | 50 | **70 ~ 95** | 待机转头水平范围 |
| `look_around_awareness_pitch_range` | 10 | **20 ~ 30** | 上下看范围 |
| `look_around_focus_interval` | 0.2 | **0.35 ~ 0.55** | 换注视点间隔 |
| `look_around_focus_interval_deviation` | 0.2 | **0.25 ~ 0.4** | 间隔浮动 |
| `look_around_lerp_time` | 0.3 | **0.45 ~ 0.7** | 转头平滑时间，调高 = 转身慢 |
| `look_around_lerp_time_deviation` | 0.05 | **0.2 ~ 0.35** | 平滑浮动 |
| `look_around_lerp_bias` | 0.5 | **0.55 ~ 0.75** | 转头偏置 |

### 战斗姿态

| 参数 | 原版 | 推荐 | 含义 |
|---|---|---|---|
| `combat_crouch_chance` | 0.4 | **0.2 ~ 0.35** | 交火时蹲下概率 |
| `combat_dodge_command_duration` | 1.2 | **0.7 ~ 1.0** | 闪避动作时长 |
| `combat_dodge_command_duration_deviation` | 0.2 | **0.3 ~ 0.4** | 时长浮动 |

---

## 二、转向参数（每档位 LookAngle）

8 个难度档，每档 6 个值。

### 档位分布（原包）

| 档位 | bot 数量 | 特点 |
|---|---|---|
| `ProTop` | 23 | 顶级，原包写成无限加速度 |
| `ProSteady` | 540 | 稳健型，数量最多 |
| `ProFast` | 385 | 快枪型 |
| `ProPrecise` | 147 | 精准型 |
| `ProSlow` | 139 | 慢速型 |
| `RankRifler` | 142 | 步枪手 |
| `RankDuelist` | 134 | 突破手 |
| `RankOthers` | 199 | 其他 |

### 6 个字段

| 字段 | 含义 | 原版 | 推荐 |
|---|---|---|---|
| `LookAngleMaxAccelNormal` | 平时转向加速度上限 | 9000 | **1300 ~ 2000** |
| `LookAngleStiffnessNormal` | 平时转向刚度 | 900 | **280 ~ 400** |
| `LookAngleDampingNormal` | 平时转向阻尼 | 99 | **110 ~ 130** |
| **`LookAngleMaxAccelAttacking`** | **交火转向加速度（锁头主因）** | **9000~99999** | **1200 ~ 2500** |
| `LookAngleStiffnessAttacking` | 交火转向刚度 | 990 | **300 ~ 460** |
| `LookAngleDampingAttacking` | 交火转向阻尼 | 90 | **95 ~ 125** |

### 弹簧模型怎么理解

```
MaxAccel   → 加速度上限，决定甩枪起步多猛
Stiffness  → 刚度，越大越快贴到目标角
Damping    → 阻尼，越大越肉、越过冲
```

高刚度 + 低阻尼 = 没有过冲、一次到位 = 「瞬移吸附」的观感。

真实高手：`Accel 1500~2500`、`Stiffness 400~600`、`Damping 90~120`。

> `ProTop` 档的 `MaxAccel` 在原包里是 60 多个 `9`，数学上等于无限加速度，每一帧都能零代价把枪口甩到头上。这是锁头最直接的来源。

---

## 三、开火节奏（attack 数组）

6 种武器 × 5 个字段。

| 字段 | 含义 |
|---|---|
| `duration` | 一次连射持续多久 |
| `duration_deviation` | 上一条的随机浮动 |
| `cadence` | 每发之间的间隔（调大 = 射速慢、有顿挫） |
| `cooldown` | 打完一轮停顿多久 |
| `cooldown_deviation` | 冷却的随机浮动 |

原版（步枪）：`[ 0.23, 0.11, 0.05, 0.15, 0.05 ]`

推荐（步枪）：`[ 0.14, 0.16, 0.18, 0.60, 0.25 ]`

`cadence` 从 0.05 → 0.18、`cooldown` 从 0.15 → 0.60，开火变得断断续续，能明显减轻「扫射全中头」。

---

## 四、服务器 CFG

写在 `cfg/my_bot_*.cfg`，控制感知与移动。

| cvar | 原版 | 推荐 | 作用 |
|---|---|---|---|
| `bot_difficulty` | 5 | **1 或 0** | 官方难度档 |
| `custom_bot_difficulty` | 5 | **1 或 0** | 自定义难度档 |
| `bot_max_vision_distance_override` | 30000 | **2200** | 视野距离，30000 = 全图透视 |
| `bot_coop_idle_max_vision_distance` | 30000 | **1600** | 协同待机视野 |
| `nav_max_view_distance` | 30000 | **2200** | 导航视野 |
| `nav_potentially_visible_dot_tolerance` | -1 | **0.7** | 视锥判定，-1 = 无视朝向 360° 全知 |
| `nav_smooth_spring_yaw_rotation_speed` | 999999 | **260** | **弹簧转向速度，180° 瞬秒的根源** |
| `nav_smooth_spring_yaw_threshold` | 359 | **90** | 弹簧阈值，359 = 整圈都不打折 |
| `ai_use_visibility_cache` | 2 | **1** | 可见性缓存等级 |
| `sv_jump_spam_penalty_time` | 0 | **1.2** | 连跳惩罚，0 = 无限跳着开枪 |
| `sv_staminajumpcost` | 0 | **0.25** | 跳跃体力消耗 |
| `sv_timebetweenducks` | 0 | **0.6** | 蹲间隔，0 = 无限蹲跳 |
| `weapon_accuracy_nospread` | 1 | **0** | 武器散布，1 = 关闭散布（跑打也精准） |
| `bot_aim` | `head` | **`mixed`** | 瞄准部位，head = 只打头 |
| `bot_autodifficulty_threshold_high` | 20.0 | **40.0** | 动态难度上阈，拉满可禁用自动变强 |
| `bot_autodifficulty_threshold_low` | -20.0 | **40.0** | 动态难度下阈 |

---

## 五、预设对照

| 预设 | reaction_time | angle_tolerance | AccelAttacking (ProTop) | spring | 适用 |
|---|---|---|---|---|---|
| 原版锁头 | 0.02 | 0.1 | 99999 | 999999 | 还原出厂 |
| 高手 | 0.26 | 3.2 | 3600 | 640 | faceit 8~10 |
| 很软 | 0.45 | 11.0 | 2300 | 260 | 明显迟钝、会马枪 |
| 菜鸟 | 0.65 | 20.0 | 1400 | 120 | 练枪用 |

---

## 六、调参思路

想更软，按这个顺序动：

1. **先调反应**：`reaction_time` 和 `aim_ready_angle_tolerance`
   —— 这两个对观感影响最大，改一个就有明显变化
2. **再调转向**：各档 `LookAngleMaxAccelAttacking` 和 `DampingAttacking`
   —— 决定"甩枪"像不像人
3. **最后调感知**：cfg 里的视野和视锥
   —— 改这里最容易被误认为"变聪明/变笨"

一次只动一类，否则分不清是哪项起的作用。

---

## 七、注意事项

- `reaction_time` 这类 cvar 若被 Valve 更新移除，控制台会报 `Unknown command`，此时 cfg 那行失效，但 VPK 层参数仍然有效
- `bot_difficulty` 只对之后新生成的 bot 生效，改完要重开整局
- cfg 改动可以用 `exec my_bot_normal_config.cfg` 热重载，VPK 不行
