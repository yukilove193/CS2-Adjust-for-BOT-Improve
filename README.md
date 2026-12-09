# CS2-Adjust for BOT-Improve

> 把 CS2 机器人从「外挂级锁头」调回「正常人水平」的可视化调节工具

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D4?logo=windows)
![GUI](https://img.shields.io/badge/GUI-ttkbootstrap-4B8BBE)
![License](https://img.shields.io/badge/License-MIT-green)

**作者：TobyLee**

---

## 这是什么

CS2 的 bot 常常表现得像开挂：**锁头、提前枪、180° 瞬秒、跳起来照样爆头、几乎不马枪**。

这些不是错觉，也不是单一原因——它来自两个层面同时被拉满：

| 层面 | 文件 | 控制什么 |
|---|---|---|
| 瞄准弹簧模型 | `botprofile.vpk` 里的 `botprofile.kv3` | 枪口转向的加速度 / 刚度 / 阻尼 |
| 感知与移动 | `cfg/*.cfg` 里的服务器 cvar | 能看多远、是否透视、能否跳射 |

本工具把这两层**所有可调参数**集中到一个图形界面里。拖动滑块 → 点保存 → 重开服务器，就能把 bot 变成你想要的样子。

不需要懂 VPK 二进制格式，也不需要手改配置文本。

![主界面](docs/screenshots/01-aim.png)

---

## 功能

- **28 个瞄准参数**，每个都带中文说明和「调大更软 / 调小更软」方向标注
- **8 个难度档 × 6 个转向参数**，逐档精调（`ProTop` / `RankRifler` / `RankOthers` …）
- **6 种武器的开火节奏**，独立设置连射时长、射速、冷却
- **8 个服务器 cvar**，一键写入三个 cfg 文件
- **4 套预设**：原版锁头 → 高手 → 很软 → 菜鸟
- **个体抖动**：按 bot 名字做哈希加随机偏移，避免全队一个模子
- **参数参照表**：按症状查表，不用一个个试
- **导出 / 导入配置**：把调好的方案存成 JSON 分享
- **自动备份**：每次保存前生成 `.tuner.bak`，随时还原
- **多主题**：18 套配色（nord / dracula / tokyo-night / gruvbox …）
- **四个参数页均可滚动**，小屏也不会看不到内容

<table>
<tr>
<td><img src="docs/screenshots/02-look.png" width="420"></td>
<td><img src="docs/screenshots/03-attack.png" width="420"></td>
</tr>
<tr>
<td><img src="docs/screenshots/04-cfg.png" width="420"></td>
<td><img src="docs/screenshots/05-ref.png" width="420"></td>
</tr>
</table>

---

## 安装

### 方式一：下载免安装版（推荐，无需任何环境）

到 [Releases](../../releases) 下载 `CS2BotTuner-onedir.zip`，解压后双击 `CS2BotTuner.exe` 即可。

**不需要安装 Python，不需要 pip，不需要任何依赖**——运行时已打包在内。

> ⚠️ 必须保留同目录的 `_internal` 文件夹，单独拷 exe 无法运行。
> `_internal/python312.dll` 就是内置的 Python 运行时。

### 方式二：从源码运行（需要 Python）

```bash
git clone https://github.com/yukilove193/CS2-Adjust-for-BOT-Improve.git
cd CS2-Adjust-for-BOT-Improve
pip install -r requirements.txt
python run.py
```

指定主题启动：

```bash
python run.py --theme dracula-dark
```

自己打包成免安装版：

```bash
python build_exe.py           # 生成发布包
```

---

## 使用

### 五步流程

1. **关闭 CS2 服务器和 Panel.exe**（运行中 VPK 被占用，写入会失败）
2. 启动本工具，确认顶部 **VPK 路径** 指向真正被加载的那个文件
3. 选一个预设，或者自己拖滑块调
4. 依次点右下角三个按钮：
   - `应用到 VPK` — 写入主 VPK
   - `同步难度库` — 同步 High / Medium / Low，防止被 Panel 覆盖
   - `写入 CFG` — 修改三个服务器配置文件
5. **重新启动服务器**，进游戏控制台执行：
   ```
   exec my_bot_normal_config.cfg
   ```

### 验证是否生效

游戏控制台敲：

```
nav_smooth_spring_yaw_rotation_speed
bot_max_vision_distance_override
bot_difficulty
```

期望看到 `260.000000` / `2200` / `1`，而不是 `999999.000000` / `30000` / `5`。

### 文件位置很关键

`gameinfo.gi` 里写的是：

```
Game  csgo/overrides/botprofile.vpk
```

所以**只有 `overrides\botprofile.vpk` 被真正加载**。`High/` `Medium/` `Low/` 三个子目录是 Panel 切换难度时的素材库，切换时会把对应文件复制上去覆盖你改的内容——这就是「改了没效果」最常见的原因。

---

## 症状 → 调什么

| 症状 | 参数 | 原版 | 建议 |
|---|---|---|---|
| 提前枪 / 像透视 | `reaction_time` | 0.02 | **0.5 ~ 0.8** |
| 提前枪 / 像透视 | `bot_max_vision_distance_override` | 30000 | **2200** |
| 提前枪 / 像透视 | `nav_potentially_visible_dot_tolerance` | -1 | **0.7** |
| 不马枪 / 永远命中 | `aim_ready_angle_tolerance` | 0.1 | **8 ~ 20** |
| 不马枪 / 永远命中 | `aim_punch_angle_reaction_chance` | 1.0 | **0.05 ~ 0.3** |
| 180° 拉枪瞬秒 | `nav_smooth_spring_yaw_rotation_speed` | 999999 | **260** |
| 180° 拉枪瞬秒 | `aim_target_acquisition_angle_penalty` | 0.0 | **0.02 ~ 0.045** |
| 跳射锁头 / 跑打爆头 | `sv_jump_spam_penalty_time` | 0 | **1.2** |
| 跳射锁头 / 跑打爆头 | `weapon_accuracy_nospread` | 1 | **0** |
| 跟枪太死 / 粘头 | `aim_target_tracking_lerp_time` | 0.01 | **0.4 ~ 0.7** |
| 整体还是太强 | `bot_difficulty` | 5 | **1 或 0** |

完整对照见 [docs/PARAMETERS.md](docs/PARAMETERS.md)，或程序里的「参数参照」页。

---

## 原理

### 1. 弹簧模型（LookAngle 三件套）

bot 的枪口朝向不是瞬间设定，而是由「弹簧-阻尼」系统插值过去：

| 参数 | 含义 | 影响 |
|---|---|---|
| `MaxAccel` | 加速度上限 | 起步有多猛 |
| `Stiffness` | 刚度 | 多快贴到目标角，越大越硬 |
| `Damping` | 阻尼 | 多快停下来，越大越肉 |

原包交火态是 `MaxAccel=9000 / Stiffness=990 / Damping=90`——高刚度 + 低阻尼等于没有过冲，一次到位，观感就是「瞬移吸附」。

更夸张的是 `ProTop` 那 23 条（`ZywOo`、`donk`、`m0NESY`…）的 `MaxAccel` 被写成 **60 多个 9**，数学上等于无限加速度，每帧都能零代价把枪口甩到头上。

真实人类高手的手感：`Accel 1500~2500`、`Stiffness 400~600`、`Damping 90~120`。阻尼偏高会带来「甩过头再拉回来」的过冲感，这正是人味的来源。

### 2. 反应链条

bot 看见目标后要经过：

```
反应延迟 → 开始锁定 → 插值抬手 → 对准判定 → 开火
```

原包这条链总共不到 100ms：

```
reaction_time              0.02 秒   （人类 200~250ms）
aim_target_acquisition     0.05 秒
aim_max_duration           0.05 秒
```

全部放大 5~10 倍，bot 就会慢半拍。

### 3. 对准判定容差（不马枪的关键）

```kv3
aim_ready_angle_tolerance = 0.1
```

意思是准星和目标夹角小于 **0.1 度** 就认为「瞄好了，可以开枪」。0.1 度在 1000 单位距离上只有 ±1.7 单位偏移——等于永远精确命中。

改成 8~20 度，bot 会带着明显误差开火，这就是正常的马枪。

### 4. 感知放大

```
bot_max_vision_distance_override 30000
nav_max_view_distance 30000
```

地图尺度通常 4000~8000 单位，30000 等于整张图无死角可见。

```
nav_potentially_visible_dot_tolerance -1
```

这是视锥点积阈值，`-1` 表示**不检查朝向**——侧后方 180° 也能直接感知到你。这就是「透视」的来源。改成 `0.7` 之后只认正前方约 45°。

### 5. 为什么必须重开服务器

`botprofile.vpk` 在启动时由 `gameinfo.gi` 挂载，运行中替换文件不会被重新读取。cfg 里的 cvar 虽然能 `exec` 重载，但 `bot_difficulty` 之类只对之后新生成的 bot 生效。所以最稳妥是整局重开。

---

## 常见问题

**Q: 改完没感觉，bot 还是锁头**

按顺序排查：

1. 有没有点「应用到 VPK」？只拖滑块不保存是没用的
2. 有没有重开服务器？运行中换文件不生效
3. 控制台敲 `nav_smooth_spring_yaw_rotation_speed` 看回显。还是 `999999` 说明 cfg 没加载 → 手动 `exec my_bot_normal_config.cfg`
4. 有没有用 Panel.exe 切过难度？切过会覆盖 VPK，需要重新点「应用到 VPK」+「同步难度库」

**Q: 控制台报 Unknown command**

Valve 更新后移除了该 cvar。此时 cfg 那一行失效，但 botprofile 那一层（default 段 + LookAngle）仍然有效，可以继续靠它调。

**Q: 能不能只削弱某一类 bot？**

可以。在「转向参数」页只改对应档位那一行，其它档位不动。每条 bot 的档位由名字前缀决定（`ProTop+` / `RankRifler+` / `RankOthers+` …）。

**Q: 个体抖动是什么？**

按每条 bot 的名字做哈希，给参数加 ±N% 的固定偏移，让同档位的 bot 手感不再完全一致。设 0 关闭。

**Q: exe 打不开 / 一闪就退**

必须保留整个文件夹（含 `_internal`）。单独拷 exe 无法运行。

**Q: 会不会被 VAC？**

本工具只修改本地 bot 配置文件（`botprofile.vpk` 和 `cfg`），属于服务器端离线配置，不注入游戏进程、不改内存。

---

## 项目结构

```
CS2-Adjust for BOT-Improve/
├─ run.py                  启动入口
├─ requirements.txt
├─ build_exe.py            打包脚本
├─ src/
│  ├─ botcore.py           VPK 读写核心
│  ├─ spec.py              参数定义表
│  ├─ bottuner.py          GUI 主程序
│  └─ ui/
│     └─ widgets.py        Tooltip / 参数行 / 滚动容器
├─ tests/
│  ├─ test_core.py         VPK 读写回归测试
│  └─ test_gui.py          GUI 冒烟测试
└─ docs/
   ├─ BUILD.md             构建与环境说明
   ├─ PARAMETERS.md        完整参数手册
   └─ screenshots/
```

---

## 技术备注

这个 `botprofile.vpk` 是非标准布局，实测结构：

```
0x000..0x01C   header 28 字节
               [0:4]   签名 34 12 AA 55
               [4:8]   版本 2
               [8:12]  treeSize = 309
               [12:16] archiveIndex
0x01C          目录树，以 "kv3\0" 开头
0x14E (334)    数据区起点，前 3 字节是 \0\0\0
```

关键发现：

1. `bt_config.kv3` 和 `botprofile.kv3` 两个条目的 offset 都指向 `334`，也就是前者只是后者的前 16386 字节。**改一次 default 段，两份配置同时生效。**
2. 数据区尾部有约 46 字节非 UTF-8 二进制垃圾，必须原样保留。用 `decode(errors='replace')` 会把它变成 U+FFFD 再编码回去，导致 VPK 损坏。
3. 换行符是 CRLF / LF 混合，正则批量替换参数时必须容忍行尾 `\r`。

这些细节都写进了 `tests/test_core.py` 的回归测试里。

---

## 贡献

欢迎提 Issue 和 PR。改动 `botcore.py` 之前请先跑：

```bash
cd tests
python test_core.py
```

---

## License

[MIT](LICENSE) © TobyLee
