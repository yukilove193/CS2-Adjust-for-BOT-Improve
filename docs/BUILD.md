# 构建与运行环境

Author: TobyLee

---

## 结论先说

**最终用户不需要任何环境。**

release 里的两个 zip 包已经内含 Python 解释器和全部依赖，
解压双击即可运行。只有想改代码或自己重新打包时才需要装环境。

---

## 最终用户（免安装）

| 包 | 解压后 | 说明 |
|---|---|---|
| `CS2BotTuner-onedir.zip` | `CS2BotTuner.exe` + `_internal/` | 推荐，启动约 3 秒 |
| `CS2BotTuner-onefile.zip` | `CS2BotTuner.exe` | 单文件，首次启动自解压 |

`_internal/` 里包含：

```
python312.dll          内置 Python 3.12 运行时
python3.dll
_tcl_data/             Tk 界面资源
_tk_data/
base_library.zip       Python 标准库
ttkbootstrap/          主题引擎
```

这就是为什么不需要安装 Python。

### 系统要求

- Windows 10 / 11（64 位）
- 无需管理员权限
- 无需 .NET / Visual C++ 运行库（已静态链接）

---

## 开发者（改代码或重新打包）

### 环境要求

| 项 | 版本 |
|---|---|
| Python | 3.9 ~ 3.13（推荐 3.12） |
| 操作系统 | Windows（GUI 用了 Win32 DPI API，其他平台会跳过） |

### 安装依赖

```bash
pip install -r requirements.txt
```

`requirements.txt` 内容：

```
ttkbootstrap>=2.0     # GUI 主题引擎，必需
pyinstaller>=6.0      # 仅打包时需要
```

### 运行

```bash
python run.py
python run.py --theme dracula-dark
```

### 测试

```bash
python tests/test_core.py    # VPK 读写回归测试
python tests/test_gui.py     # GUI 冒烟测试
```

`test_core.py` 需要一份真实的 `botprofile.vpk` 作为样本，按以下顺序查找：

1. 环境变量 `BOTPROFILE_SAMPLE`
2. `D:\cs2bot\overrides\botprofile.vpk.orig.bak`
3. `D:\cs2bot\overrides\botprofile.vpk`

都找不到时会跳过（退出码 0），不算失败。

### 打包

```bash
python build_exe.py            # 两种都打
python build_exe.py onedir     # 只要文件夹版
python build_exe.py onefile    # 只要单文件版
```

产物：

```
dist/CS2BotTuner/              文件夹版
dist/CS2BotTuner_单文件.exe     单文件版
CS2BotTuner-onedir.zip
CS2BotTuner-onefile.zip
```

---

## 打包参数说明

```bash
--onedir --windowed
--contents-directory _internal      # 运行时目录单独放，exe 更干净
--name CS2BotTuner

# 单文件版额外加：
--onefile
--runtime-tmpdir .                  # 关键：解压到 exe 旁边
```

### 为什么必须用 `--runtime-tmpdir .`

单文件版启动时会先解压到临时目录。默认用系统 `%TEMP%`，
在部分受限环境（TEMP 不可写、杀软拦截）下会报：

```
Could not create temporary directory!
```

加 `--runtime-tmpdir .` 让它解压到 exe 所在目录，可以规避这个问题。

### 为什么不用 `--onefile` 作为默认

单文件每次启动都要解压约 34 MB，慢 5~8 秒，且更容易被杀软误报。
文件夹版启动快、稳定，是推荐分发的形式。

### 必须打包的隐藏导入

```
--hidden-import botcore
--hidden-import spec
--hidden-import ui.widgets
--hidden-import ttkbootstrap
--collect-all ttkbootstrap
```

`ttkbootstrap` 会动态加载主题资源，不加 `--collect-all` 打包后切换主题会失败。

---

## 常见构建问题

**Q: 打包后启动闪退**

用 console 模式重新构建看报错：

```bash
pyinstaller --onedir --console --name debug_build --paths src run.py
```

**Q: 打包后切主题报错**

少了 `--collect-all ttkbootstrap`，主题数据没打进去。

**Q: 打包后找不到 botcore**

少了 `--paths src` 或 `--hidden-import`。

**Q: 杀软报毒**

PyInstaller 打包的 exe 常被误报（因为自解压行为类似打包器）。
可以给 exe 做代码签名，或在 release 页面说明。文件夹版误报率更低。

---

## 目录依赖关系

```
run.py
 └─ 把 src/ 加入 sys.path
     └─ src/bottuner.py          主界面
         ├─ src/botcore.py       VPK 读写（纯标准库）
         ├─ src/spec.py          参数定义（纯数据）
         └─ src/ui/widgets.py    UI 组件
             └─ ttkbootstrap     外部依赖
```

`botcore.py` 只依赖 `struct` / `zlib` / `re` / `os`，没有任何第三方依赖，
可以单独拿去做脚本工具。
