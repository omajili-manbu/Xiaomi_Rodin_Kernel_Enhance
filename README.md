# Xiaomi Rodin Kernel — 6.18 LTS Rebase

[![Kernel](https://img.shields.io/badge/kernel-6.18.x_LTS-blue)](https://kernel.org)
[![Base](https://img.shields.io/badge/base-AOSP%20android17--6.18--lts-blue)](https://android.googlesource.com/kernel/common/+/refs/heads/android17-6.18-lts)
[![Vendor](https://img.shields.io/badge/vendor-MiCode%20bsp--rodin--v--oss-orange)](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/bsp-rodin-v-oss)
[![Root](https://img.shields.io/badge/Root-SukiSU--Nova-green)](https://github.com/SukiSU-Nova/SukiSU-Nova)
[![RAM](https://img.shields.io/badge/RAM-16GB%20ONLY-red)](#重要安全警告--critical-safety-warning)
[![License](https://img.shields.io/badge/license-GPL--2.0-lightgrey)](LICENSES)

本分支（`bsp-rodin-c-rebase`）将小米 **rodin** 设备（Redmi Turbo 4 / POCO X7 Pro，联发科 MT6899 / 天玑 8400-Ultra）的完整内核支持从官方 6.6 开源基线 [`bsp-rodin-v-oss`](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/bsp-rodin-v-oss) 前移重建到 **Linux 6.18 LTS**（AOSP `android17-6.18-lts`），并将厂商驱动**全量内建（`=y`）**编入内核镜像，运行期不再装载任何出厂闭源 `.ko` 模块。
<br>This branch (`bsp-rodin-c-rebase`) forward-ports and rebuilds full kernel support for Xiaomi **rodin** devices (Redmi Turbo 4 / POCO X7 Pro, MediaTek MT6899 / Dimensity 8400-Ultra) from Xiaomi's official 6.6 OSS baseline [`bsp-rodin-v-oss`](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/bsp-rodin-v-oss) onto **Linux 6.18 LTS** (AOSP `android17-6.18-lts`). All vendor drivers are compiled **built-in (`=y`)** directly into the kernel image, with **zero stock closed-source `.ko` blobs loaded at runtime**.

> 如果你需要日常稳定使用、12GB 内存机型支持或 SuSFS 隐藏，请前往 6.6 稳定线主分支 [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream)。本 README 仅覆盖 6.18 重建分支。
> <br>For daily-driver stability, 12GB RAM device support, or SuSFS hiding, please use the 6.6 LTS stable branch [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream). This README covers the 6.18 rebase tree only.

---

## 重要安全警告 / Critical Safety Warning

> [!CAUTION]
> **仅限 16GB 内存机型！12GB 内存配置设备严禁刷入！**
> <br>**16GB RAM MODELS ONLY! DO NOT FLASH ON 12GB RAM DEVICES!**
>
> - 实测在 **12GB 内存**的 rodin 设备上刷入本 6.18 内核会触发联发科固件漏洞——固件会自行写坏持久分区，导致设备**永久变砖**（症状包括但不限于 TEE 损坏、基带损坏、分区表损坏），仅 fastboot 模式可进入，任何软件手段均无法恢复，只能官方售后返厂维修。
>   <br>Tested on **12GB RAM** rodin units: flashing this 6.18 kernel triggers a MediaTek firmware bug where the firmware itself corrupts persistent partitions, **permanently bricking** the device (broken TEE, dead baseband, wiped partition table, etc.). Only fastboot remains accessible; no software can recover it, and official RMA service is the only fix.
> - 本分支 CI 产出的 AnyKernel3 卡刷包内置**双重安全门（fail-closed）**：设备代号校验（`do.devicecheck=1` + `device.name1=rodin`）与运行内存校验（`/proc/meminfo` `MemTotal >= 15,000,000 kB`）。**请勿绕过或修改安全门。**
>   <br>Official CI AnyKernel3 packages ship with **dual fail-closed safety gates**: a device codename check (`do.devicecheck=1` + `device.name1=rodin`) and a RAM check (`/proc/meminfo` `MemTotal >= 15,000,000 kB`). **Do not attempt to bypass them.**
> - 12GB 内存用户请使用 6.6 稳定分支 [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream)。
>   <br>12GB RAM users should use the 6.6 stable branch [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream) instead.

---

## 支持设备与状态 / Supported Devices & Status

| 设备 / Device | 代号 / Codename | 内存要求 / RAM | 系统 / OS | 当前状态 / Status |
|---|---|---|---|---|
| Redmi Turbo 4 | `rodin` | **仅限 16GB / 16GB ONLY** | HyperOS 3 / 4（Android 16 / 17） | Beta 测试中 / Beta |
| POCO X7 Pro | `rodin` | **仅限 16GB / 16GB ONLY** | HyperOS 3 / 4（Android 16 / 17） | 未实机验证（同源）/ Untested (same source) |

> **说明：** POCO X7 Pro 未在实机上验证过，但小米对两款机型使用同一套内核源码。当前 6.18 分支处于 **Beta / 尝鲜测试**阶段，欢迎携带日志开 [Issue](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/issues) 反馈问题。
> <br>**Note:** Untested on POCO X7 Pro hardware, though Xiaomi ships the same kernel source for both variants. This 6.18 line is currently in **Beta / testing** — bug reports with logs are welcome in [Issues](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/issues).

---

## 特性亮点 / Features

### 内核基线与硬件适配 / Kernel Baseline & Hardware Support

- **Linux 6.18 LTS**：基于 AOSP `android17-6.18-lts`，由 CI 每周一自动合并上游安全与稳定修复
  <br>**Linux 6.18 LTS**: based on AOSP `android17-6.18-lts`, with weekly automated upstream merges via CI
- **全量内建驱动（零闭源 `.ko` 装载）**：完整前移并内建 MT6899 与小米外设栈（显示、触控、快充、音频、摄像头、Mali-G720 GPU、WLAN、基带、TEE/FF-A、马达等），并已适配 HyperOS 3 与 HyperOS 4
  <br>**Fully built-in vendor stack (zero closed `.ko` blobs loaded)**: MT6899 and Xiaomi peripheral stacks (display, touch, fast charging, audio, camera, Mali-G720 GPU, WLAN, modem, TEE/FF-A, haptics, etc.) forward-ported and linked built-in, supporting both HyperOS 3 and HyperOS 4
- **Rust 内核支持**：启用 `CONFIG_RUST=y` 以提供 6.18 原生 Rust 实现的 `/dev/ashmem`（stock HyperOS 启动必需）
  <br>**In-kernel Rust enabled**: `CONFIG_RUST=y` provides 6.18's native Rust `/dev/ashmem` driver required by stock HyperOS userspace

### Root 方案 / Root Solution

- 内置 **[SukiSU-Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)**（`drivers/kernelsu`，非 LKM 加载），CI 每周一自动追踪并同步上游 stable release tag，同时触发构建
  <br>**[SukiSU-Nova](https://github.com/SukiSU-Nova/SukiSU-Nova)** built directly in-tree (`drivers/kernelsu`, non-LKM), auto-tracked from upstream stable release tags every Monday by CI with automatic build dispatch
- **注意**：6.18 分支**不含 SuSFS**；需要 SuSFS 请使用 6.6 分支 [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream)
  <br>**Note**: this 6.18 branch does **not** include SuSFS; use [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream) if you need SuSFS

### 编译与系统特性 / Compiler & System Features

- 全核 **Cortex-A725** 编译优化（`-mcpu=cortex-a725`，Android `clang-r614150` + Rust `1.98.1`）
  <br>**Cortex-A725** compiler tuning (`-mcpu=cortex-a725`, Android `clang-r614150` + Rust `1.98.1`)
- **ZRAM 全压缩后端**：内建 LZ4 / LZ4HC / ZSTD / LZO / DEFLATE / 842（默认 LZ4），启用写回与多压缩槽支持
  <br>**ZRAM with full compression backends**: built-in LZ4 / LZ4HC / ZSTD / LZO / DEFLATE / 842 (default LZ4), with writeback and multi-comp support
- **TCP BBR** 拥塞控制与 `fq` / `fq_codel` 队列调度；**EROFS ZSTD** 压缩支持
  <br>**TCP BBR** congestion control with `fq` / `fq_codel` queueing disciplines; **EROFS ZSTD** decompression support
- **CFI Permissive**（`CONFIG_CFI_PERMISSIVE=y`），保持与外部预编件的兼容性
  <br>**CFI Permissive** (`CONFIG_CFI_PERMISSIVE=y`) for compatibility with externally built components

---

## 下载、刷入与反馈 / Downloads, Flashing & Feedback

- **预编译发布包**：[Releases](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/releases)（查找 `6.18` 预发布版本）或 [Actions](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/actions) 中 `build-kernel`（target `618`）产出的 `AnyKernel3_6.18_beta (16GB RAM ONLY!).zip` 与配套 SukiSU-Nova 管理器 APK
  <br>**Prebuilt packages**: [Releases](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/releases) (look for `6.18` pre-releases) or GitHub [Actions](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/actions) artifacts from `build-kernel` (target `618`): `AnyKernel3_6.18_beta (16GB RAM ONLY!).zip` and the paired SukiSU-Nova manager APK
- **刷入建议**：刷入前请先备份当前 `boot` 分区；确认设备为 **16GB 内存的 `rodin`** 后，在 Recovery（如 OrangeFox / TWRP）或兼容内核刷入工具中直接刷入 AnyKernel3 压缩包，并安装配套的 SukiSU-Nova 管理器 APK
  <br>**Flashing**: back up your current `boot` partition first; after verifying your device is a **16GB RAM `rodin`**, flash the AnyKernel3 zip via a compatible recovery (e.g. OrangeFox / TWRP) or kernel flasher, and install the paired SukiSU-Nova manager APK
- **问题反馈**：请附带 `dmesg` / `logcat` / pstore 日志及复现步骤提交 [Issue](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/issues)
  <br>**Bug reports**: open an [Issue](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/issues) with `dmesg` / `logcat` / pstore logs and reproduction steps

---

## 架构设计（开发者参考）/ Architecture Overview (For Developers)

与 6.6 稳定线沿用 stock `vendor_dlkm` 外部 `.ko` 模块不同，6.18 相对 6.6 的内核内部 ABI 与结构体布局已发生大幅演进，强行维持二进制兼容垫片既脆弱又不可持续。因此本分支采用**全量内建（`=y`）+ 内核侧装载闸门**架构：
<br>Unlike the 6.6 line that loads stock `vendor_dlkm` `.ko` modules, kernel internal ABIs and structs changed substantially between 6.6 and 6.18. Rather than maintaining brittle binary shims, this branch uses a **fully built-in (`=y`) + in-kernel load-gate** architecture:

1. **Vendor 驱动前移与内建化 / Vendor Forward-Port & Built-in Linking**
   <br>以出厂 `vendor_dlkm` / `vendor_boot` / `system_dlkm` 的模块面为对账基线，将设备模块与技术模块逐件前移至 6.18 API 并以 `=y` 链接进 `vmlinux`；关键闭源功能件（如 `mitee` TEE/FF-A、`bootmonitor`、小米触控栈、`miwill`/`minet`/`lb`、`migt`、`millet` 冻结链等）按实证等价方式在源码树内重建。
   <br>Tracked against the stock `vendor_dlkm` / `vendor_boot` / `system_dlkm` module surface, vendor drivers are forward-ported to 6.18 APIs and linked as `=y` into `vmlinux`. Critical proprietary units (`mitee` TEE/FF-A, `bootmonitor`, Xiaomi touch stack, `miwill`/`minet`/`lb`, `migt`, `millet` freezer chain, etc.) are reconstructed in-tree to match stock behavior.
2. **模块装载闸门（`CONFIG_RODIN_BUILTIN_SKIP` + `CONFIG_RODIN_BLOB_DROP`）/ In-Kernel Module Load Gate**
   <br>内核侧直接拦截出厂用户态 `init` 的模块装载请求：
   <br>The kernel intercepts stock userspace `init` module load requests via two mechanisms:
   - **内建跳过注册表（`CONFIG_RODIN_BUILTIN_SKIP`）**：构建期自动从 `vmlinux.o` 的 `.modinfo` 收集全部内建模块名，运行期用户态尝试装载同名 `.ko` 时直接返回成功，避免重复装载与 ABI 报错。
     <br>**Built-in skip registry (`CONFIG_RODIN_BUILTIN_SKIP`)**: harvests all built-in module names from `vmlinux.o`'s `.modinfo` at build time and transparently returns success when stock userspace tries to load an already built-in `.ko`.
   - **策略丢载名单（`CONFIG_RODIN_BLOB_DROP_LIST`，当前 24 项）**：覆盖 HyperOS 3 与 HyperOS 4 中无运行期必要消费者或由上游/树内能力替代的闭源 blob（如 `mkp`、`fpsgo`、`task_turbo_v`、`node_cache`、`rss_monitor` 等），同样应答成功而不加载——这一点对 HyperOS 4 尤为关键（OS4 `init` 将模块装载失败视为致命错误并中止启动）。
     <br>**Policy drop list (`CONFIG_RODIN_BLOB_DROP_LIST`, 24 entries)**: covers closed-source HyperOS 3 & 4 blobs that are unnecessary or superseded in-tree (e.g. `mkp`, `fpsgo`, `task_turbo_v`, `node_cache`, `rss_monitor`, etc.), answering success without loading — critical on HyperOS 4 where `init` treats any module load failure as fatal.
3. **原厂装载序重放 / Stock Probe-Order Replay**
   <br>内建化会改变原本 `.ko` 间的初始化时序；本树按出厂 `modules.load` / `modules.dep` 依赖关系重放关键驱动探针顺序，并通过 vendor 固件等待门闩处理内建驱动早于 `/vendor` 挂载的时序问题。
   <br>Linking modules built-in alters stock initialization ordering; this tree replays probe ordering against the stock `modules.load` / `modules.dep` sequence and gates early built-in firmware requests until `/vendor` is mounted.

---

## 关联仓库与目录结构 / Related Repositories & Tree Layout

**本分支不能单独构建**——完整构建由 **3 个配套仓库**共同组成，两棵 vendor 仓库以嵌套目录形式置于内核树根（本地由 `.git/info/exclude` 排除），须保持配套更新：
<br>**This branch cannot be built standalone** — a full build pairs **3 repositories** together, with the two vendor repositories cloned directly inside the kernel tree root (excluded from the kernel git repo via `.git/info/exclude`):

| 仓库 / Repository | 分支 / Branch | 挂载路径 / Mount Path | 职责 / Role |
|---|---|---|---|
| **[`Xiaomi_Rodin_Kernel_Enhance`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-c-rebase)**（本仓库 / this repo） | `bsp-rodin-c-rebase` | 树根 / tree root | AOSP `android17-6.18-lts` 基线 + rodin 补丁 + 装载闸门 + `rodin-ext/` 接线 + `GNUmakefile` + 内建 SukiSU-Nova<br>AOSP `android17-6.18-lts` baseline + rodin patches + module load gate + `rodin-ext/` wiring + `GNUmakefile` + in-tree SukiSU-Nova |
| **[`MTK_kernel_device_modules`](https://github.com/omajili-manbu/MTK_kernel_device_modules/tree/bsp-rodin-v-oss)** | `bsp-rodin-v-oss` | `MTK_kernel_device_modules/` | MT6899 设备模块 vendor 仓（SoC / 显示 / 触控 / 快充 / 音频 / 电源 / 小米驱动的 6.18 适配主落点）<br>MT6899 device modules vendor repo (primary home of 6.18 forward-ports for SoC / display / touch / charging / audio / power / Xiaomi drivers) |
| **[`MTK_kernel_modules`](https://github.com/omajili-manbu/MTK_kernel_modules/tree/bsp-rodin-v-oss)** | `bsp-rodin-v-oss` | `MTK_kernel_modules/` | 联发科技术模块 vendor 仓（Mali-G720 GPU / connectivity / WLAN / mtkcam / sched_cus 等 6.18 适配）<br>MediaTek technology modules vendor repo (6.18 forward-ports for Mali-G720 GPU / connectivity / WLAN / mtkcam / sched_cus, etc.) |

### 内核树关键路径 / Key Tree Paths

| 路径 / Path | 说明 / Description |
|---|---|
| [`GNUmakefile`](GNUmakefile) | 构建入口：固化 5 个 vendor 接线变量、`MTK_PLATFORM=mt6899`、工具链路径与 `ARCH=arm64` / `LLVM`<br>Build entry point: pins the 5 vendor wiring variables, `MTK_PLATFORM=mt6899`, toolchain paths, and `ARCH=arm64` / `LLVM` |
| [`rodin-ext/`](rodin-ext) | 接线层：[`Kconfig.ext`](rodin-ext/Kconfig.ext) / [`Makefile.ext`](rodin-ext/Makefile.ext) + 149 条相对 symlink 镜像，将两棵 vendor 树挂入内核 Kconfig 与 `obj-y`<br>Wiring layer: [`Kconfig.ext`](rodin-ext/Kconfig.ext) / [`Makefile.ext`](rodin-ext/Makefile.ext) + 149 relative symlinks mounting both vendor trees into kernel Kconfig and `obj-y` |
| [`drivers/kernelsu/`](drivers/kernelsu) | 内建 SukiSU-Nova 内核模块源码与版本锚点（`.sukisu_tag`）<br>In-tree SukiSU-Nova kernel module source and release anchor (`.sukisu_tag`) |
| [`tools/pahole/`](tools/pahole) | 树内自带 `pahole` v1.32 包装器（供 BTF 生成使用，不依赖系统 PATH）<br>Bundled `pahole` v1.32 wrapper used for BTF generation (independent of host PATH) |
| [`.github/workflows/build-kernel.yml`](.github/workflows/build-kernel.yml) | 可复现的 CI 完整构建配方（含工具链拉取、symlink 门禁、配置硬门与 AK3 安全门打包）<br>Reproducible end-to-end CI build recipe (toolchain fetch, symlink gate, config gates, and AK3 safety-gate packaging) |

---

## 本地构建指南 / Building Locally

### 1. 准备依赖与工具链 / Dependencies & Toolchain

- **宿主机依赖（Ubuntu / Debian）/ Host packages (Ubuntu / Debian)**：
  ```bash
  sudo apt-get install -y flex bison bc libelf-dev libdw-dev libssl-dev dwarves lz4 zip unzip
  ```
  > `libdw-dev` 为必需项：`CONFIG_RUST=y` + `CONFIG_MODVERSIONS=y` 会启用 `CONFIG_GENDWARFKSYMS`，编译 `scripts/gendwarfksyms` 需要 elfutils 开发头文件。
  > <br>`libdw-dev` is required: `CONFIG_RUST=y` + `CONFIG_MODVERSIONS=y` selects `CONFIG_GENDWARFKSYMS`, whose host tool `scripts/gendwarfksyms` links against elfutils headers/libs.
- **预编译工具链 / Prebuilt toolchains**（放在内核树上级兄弟目录 `../prebuilts/`，与 `GNUmakefile` 约定一致 / placed in sibling `../prebuilts/` matching `GNUmakefile`）：
  - Android Clang `clang-r614150` → `../prebuilts/clang/host/linux-x86/clang-r614150`
  - Android Rust `1.98.1` → `../prebuilts/rust-toolchain/linux-x86/1.98.1`
  - `bindgen-cli 0.73.2`（需使用上述 Rust 的 `cargo` 并设 `LIBCLANG_PATH=<clang-r614150>/lib` 安装；准确拉取方式可直接参考 [`.github/workflows/build-kernel.yml`](.github/workflows/build-kernel.yml)）
    <br>`bindgen-cli 0.73.2` (install via the prebuilt `cargo` with `LIBCLANG_PATH=<clang-r614150>/lib`; see [`.github/workflows/build-kernel.yml`](.github/workflows/build-kernel.yml) for exact fetch commands)

### 2. 拉取三仓并构建 / Clone All 3 Repos & Build

```bash
# 1) 克隆内核主树与两棵配套 vendor 模块仓
git clone -b bsp-rodin-c-rebase https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance.git rodin-618
cd rodin-618
git clone -b bsp-rodin-v-oss https://github.com/omajili-manbu/MTK_kernel_device_modules.git MTK_kernel_device_modules
git clone -b bsp-rodin-v-oss https://github.com/omajili-manbu/MTK_kernel_modules.git MTK_kernel_modules

# 2) 验证 Rust / bindgen 工具链就绪
make rustavailable

# 3) 生成配置并构建（如使用 rustc 1.98.1，建议置空 AutoFDO 旗标）
make gki_defconfig
make -j"$(nproc)" CFLAGS_AUTOFDO_CLANG= RUSTFLAGS_AUTOFDO_CLANG= Image Image.lz4
```

也可以在完成工具链放置后直接运行 `make`（`GNUmakefile` 缺 `.config` 时自动执行 `gki_defconfig` + `olddefconfig` 并全核构建 `Image.lz4`）。
<br>Once toolchains are in place, you can also run `make` directly (`GNUmakefile` auto-runs `gki_defconfig` + `olddefconfig` when `.config` is missing and builds `Image.lz4` across all cores).

### 3. 关键构建约束 / Key Build Constraints

- **不要运行 `make -f Makefile ...`**：会绕过 `GNUmakefile` 固化的 vendor 接线变量，导致 vendor Kconfig 符号全部静默丢失，构建看似成功但产物不可用。
  <br>**Do NOT run `make -f Makefile ...`**: it bypasses `GNUmakefile`'s pinned vendor wiring variables, silently dropping all vendor Kconfig symbols and producing a broken image.
- **仅支持树内构建与 `gki_defconfig`**：不支持 `O=` 外部输出目录；配置入口统一为 `gki_defconfig`。
  <br>**In-tree builds & `gki_defconfig` only**: out-of-tree `O=` builds are unsupported; always configure via `gki_defconfig`.
- **必须保持 `CONFIG_RUST=y` 且 `CONFIG_LTO_NONE=y`**：
  <br>**`CONFIG_RUST=y` and `CONFIG_LTO_NONE=y` are structurally required**:
  - 6.18 的 `ashmem` 为 Rust 实现（`drivers/staging/android/ashmem.rs`），关闭 `RUST` 会静默丢弃 `CONFIG_ASHMEM`，导致 stock HyperOS 用户态因缺少 `/dev/ashmem` 启动循环。
    <br>6.18's `ashmem` is implemented in Rust (`drivers/staging/android/ashmem.rs`); disabling `RUST` silently drops `CONFIG_ASHMEM`, causing stock HyperOS bootloops.
  - 在 `DEBUG_INFO_BTF=y` 下，内核 Kconfig 要求 `RUST` 与 `LTO` 互斥（`!LTO`），开启 ThinLTO 会静默关闭 `RUST` 与 `ASHMEM`。
    <br>With `DEBUG_INFO_BTF=y`, kernel Kconfig makes `RUST` and `LTO` mutually exclusive (`!LTO`); enabling ThinLTO silently drops both `RUST` and `ASHMEM`.
- **产物规格**：`arch/arm64/boot/Image.lz4`（约 44–45 MB，须为 LZ4 legacy 格式魔数 `0x184C2102`，boot 分区上限 64 MB）与 `modules.builtin`。
  <br>**Outputs**: `arch/arm64/boot/Image.lz4` (~44–45 MB, must be LZ4 legacy format magic `0x184C2102`, boot partition cap 64 MB) and `modules.builtin`.

---

## 相关分支 / Related Branches

- [`bsp-rodin-c-rebase`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-c-rebase) — 本分支，6.18 LTS 主重建线（4K 页，仅限 16GB 内存机型）
  <br>this branch, the main 6.18 LTS rebase line (4K pages, 16GB RAM models only)
- [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream) — 6.6 LTS 稳定线（内置 SukiSU-Nova + SuSFS，兼容 12GB / 16GB 机型）
  <br>6.6 LTS stable line (SukiSU-Nova + SuSFS built in, supports both 12GB and 16GB models)
- [`bsp-rodin-v-upstream-noroot`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream-noroot) — 6.6 LTS 无 Root 变体
  <br>6.6 LTS no-root variant
- [`bsp-rodin-c-port`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-c-port) — 早期在 6.18 内核上兼容 6.6 vendor 模块的对照实验（已冻结）
  <br>earlier experiment running 6.6 vendor modules on the 6.18 kernel (frozen)
- [`bsp-rodin-c-rebase-16k`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-c-rebase-16k) — 6.18 树的 16K 页尺寸实验分支（已冻结）
  <br>16K page size experiment on the 6.18 tree (frozen)

---

## 致谢 / Acknowledgements

- [MiCode/Xiaomi_Kernel_OpenSource](https://github.com/MiCode/Xiaomi_Kernel_OpenSource) — rodin 官方 6.6 内核与 vendor 开源代码（`bsp-rodin-v-oss`）
  <br>official rodin 6.6 kernel and vendor open-source releases (`bsp-rodin-v-oss`)
- AOSP `android17-6.18-lts` / 上游 Linux 6.18 LTS
  <br>AOSP `android17-6.18-lts` / upstream Linux 6.18 LTS
- [SukiSU-Nova](https://github.com/SukiSU-Nova/SukiSU-Nova) / [KernelSU](https://github.com/tiann/KernelSU) — Root 方案
  <br>root solution
- [WildKernels/AnyKernel3](https://github.com/WildKernels/AnyKernel3) / osm0sis — AnyKernel3 卡刷打包框架
  <br>AnyKernel3 flashable packaging framework

---

## 许可证 / License

本仓库遵循 **GPL-2.0**，与 Linux 内核及其上游源码保持一致，详见 [LICENSES](LICENSES)。
<br>This repository is licensed under **GPL-2.0**, following the Linux kernel and the upstream sources it is based on. See [LICENSES](LICENSES) for details.
