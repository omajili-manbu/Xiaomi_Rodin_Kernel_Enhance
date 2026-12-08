# Xiaomi Rodin Kernel Enhance

[![Kernel](https://img.shields.io/badge/kernel-6.6.x_LTS-blue)](https://kernel.org)
[![Base](https://img.shields.io/badge/base-MiCode%20bsp--rodin--v--oss-orange)](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/bsp-rodin-v-oss)
[![Root](https://img.shields.io/badge/Root-SukiSU--Ultra-green)](https://github.com/SukiSU-Ultra/SukiSU-Ultra)
[![SuSFS](https://img.shields.io/badge/Hiding-SuSFS-green)](https://gitlab.com/simonpunk/susfs4ksu)
[![License](https://img.shields.io/badge/license-GPL--2.0-lightgrey)](LICENSES)

基于小米已开源的 [`bsp-rodin-v-oss`](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/bsp-rodin-v-oss) 内核源码（AOSP `android15-6.6` GKI / 联发科）构建的 rodin 设备增强内核，并持续跟进最新 **6.6 LTS**。
<br>An enhanced Android kernel for Xiaomi **rodin** devices, built on top of Xiaomi's released [`bsp-rodin-v-oss`](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/bsp-rodin-v-oss) kernel source (AOSP `android15-6.6` GKI / MediaTek), kept in sync with the latest **6.6 LTS**.

## 特性 / Features

### Root 与隐藏 / Root & Hiding

- 内置 **SukiSU-Ultra**（`drivers/kernelsu`），由 CI 自动追踪并合并上游 stable release tag（见下方「自动化」）<br>**SukiSU-Ultra** built in (`drivers/kernelsu`), auto-tracked and merged from upstream stable release tags by CI (see "Automation" below)
- 内置 **SuSFS**，集成自 [`omajili-manbu/susfs4ksu`（`gki-android15-6.6-mod`）](https://github.com/omajili-manbu/susfs4ksu/tree/gki-android15-6.6-mod)<br>**SuSFS** built in, integrated from [`omajili-manbu/susfs4ksu` (`gki-android15-6.6-mod`)](https://github.com/omajili-manbu/susfs4ksu/tree/gki-android15-6.6-mod)
- 具备对应用隐藏可疑 SELinux 上下文/规则的能力，绑定在 SuSFS AVC 日志欺骗开关<br>Able to hide suspicious SELinux contexts/rules from apps, tied to the SuSFS AVC log spoofing switch

### 防格机 / Brick Protection

- **Baseband-guard (BBG)** LSM：在内核层拦截对关键分区/设备节点的未授权写入（来自 [vc-teahouse/Baseband-guard](https://github.com/vc-teahouse/Baseband-guard)，白名单已针对 rodin 调整）<br>**Baseband-guard (BBG)** LSM: blocks unauthorized writes to critical partitions/device nodes at the kernel level ([vc-teahouse/Baseband-guard](https://github.com/vc-teahouse/Baseband-guard), allowlist adjusted for rodin)

### 性能 / Performance

- 针对 Cortex-A725 的编译优化（clang 19+）<br>Cortex-A725 compiler tuning (clang 19+)
- **ThinLTO** 链接优化<br>**ThinLTO** link-time optimization
- **AutoFDO** 基于实际运行场景的链接优化（clang 17+）<br>**AutoFDO** link-time optimization guided by real-world profiles (clang 17+)
- **BBRv3** 作为默认 TCP 拥塞控制，**fq** 作为配套网络队列调度<br>**BBRv3** as the default TCP congestion control, with **fq** as the companion queueing discipline
- **ZSTD** 升级至 v1.5.7<br>**ZSTD** upgraded to v1.5.7
- ZRAM 内建，压缩算法补全，默认 LZ4<br>ZRAM built-in with a full compression algorithm set, default LZ4

### 稳定性修复 / Stability & Fixes

- 修复概率性开机卡死，恢复 vendor 模块兼容<br>Fixed probabilistic boot hang and restored vendor module compatibility
- 在小米官方内核基础上反向移植上游修复<br>Backported upstream fixes on top of Xiaomi's official kernel

调优理念是**性能与续航兼顾**——所有提升均来自编译时优化、更新的内核、更新的算法，以及对小米官方内核的 bug 修复，没有偏向任何一方的激进调整。
<br>The tuning philosophy is **balancing performance and battery life** — all gains come from compile-time optimizations, an up-to-date kernel, updated algorithms, and bug fixes on top of Xiaomi's official kernel, with no aggressive tweaks biased toward either side.

## 自动化 / Automation

- 每周一自动合并 AOSP `android15-6.6-lts` 上游到两条 6.6 BSP 分支（矩阵覆盖 `bsp-rodin-v-upstream` 与 `bsp-rodin-v-upstream-noroot`），有冲突自动中止并开 issue<br>Weekly merge of the AOSP `android15-6.6-lts` upstream into the two 6.6 BSP branches (matrix over `bsp-rodin-v-upstream` and `bsp-rodin-v-upstream-noroot`); on conflict the merge is aborted and a tracking issue is opened automatically
- 每周一合并 AOSP `android17-6.18-lts` 上游到 `bsp-rodin-c-rebase`，干净合并后自动触发 CI Image 构建检查<br>Weekly merge of the AOSP `android17-6.18-lts` upstream into `bsp-rodin-c-rebase`; a clean merge triggers a CI Image build check automatically
- 每周一追踪 [SukiSU-Ultra](https://github.com/SukiSU-Ultra/SukiSU-Ultra) 的 stable release tag 并自动落地到 `drivers/kernelsu`（6.6 与 6.18 两条线各自独立同步），失败即中止并开 issue<br>Weekly tracking of [SukiSU-Ultra](https://github.com/SukiSU-Ultra/SukiSU-Ultra) stable release tags, auto-landed into `drivers/kernelsu` (the 6.6 and 6.18 lines sync independently); failures abort the push and open an issue
- 以上均保留手动触发入口（GitHub Actions 页面 workflow_dispatch），随时可补跑<br>All of the above keep a manual trigger (workflow_dispatch on the GitHub Actions page) for on-demand runs

## 支持设备 / Supported Devices

| 设备 / Device | 代号 / Codename | 系统 / OS |
|---|---|---|
| Redmi Turbo 4 | rodin | HyperOS 3（Android 16） |
| POCO X7 Pro | rodin | HyperOS 3（Android 16） |

> **说明：** 未在 POCO 实机上测试过，但大概率可用——小米在 POCO 与 Redmi 机型上使用同一套内核源码。遇到问题欢迎带日志开 issue，我会尝试修复。
> <br>**Note:** Untested on POCO hardware, but it should work — Xiaomi ships the same kernel source for the POCO and Redmi variants. If you run into any issues, feel free to open an issue with logs attached, and I'll try to fix it.

## 分支 / Branches

- [`bsp-rodin-v-upstream`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream) — 本分支，主构建分支：小米官方 rodin 源码加反向移植与增强（内置 SukiSU-Ultra 与 SuSFS），Releases 由此创建<br>this branch, the main build branch: Xiaomi's official rodin source with additional backports and enhancements (SukiSU-Ultra and SuSFS built in); prebuilt images are built from it
- [`bsp-rodin-v-upstream-noroot`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-v-upstream-noroot) — 本分支的无 Root 变体：移除 SukiSU-Ultra 与 SuSFS、恢复上游语义，构建产物仅提供 AnyKernel3 可刷包<br>the no-root variant of this branch: SukiSU-Ultra and SuSFS removed and upstream semantics restored; builds ship the AnyKernel3 flashable zip only
- [`bsp-rodin-c-rebase`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-c-rebase) — 6.18 内核基线重建（进行中，详见该分支 README）<br>6.18 kernel baseline rebuild (in progress; see its own README)
- [`bsp-rodin-c-port`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/bsp-rodin-c-port) — 在 6.18 内核上兼容 6.6 vendor 模块的实验分支（已冻结）<br>running 6.6 vendor modules on the 6.18 kernel (frozen)
- [`c-rebase-16k`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/c-rebase-16k) — 6.18 树的 16K 页尺寸实验分支（已冻结）<br>16K page size experiment on the 6.18 tree (frozen)
- [`rodin-device-special`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/rodin-device-special) — rodin 设备定制文件<br>rodin device customization files
- [`rodin-lz4-v1.10.0-backport`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/rodin-lz4-v1.10.0-backport) — LZ4 v1.10.0 回移植（暂停更新）<br>LZ4 v1.10.0 backport (paused)
- [`dash-w-oss`](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/tree/dash-w-oss) — REDMI Turbo 5 Max（Android W）小米功能定制更新的参考内核<br>reference kernel for the REDMI Turbo 5 Max (Android W) Xiaomi feature customization updates

## 计划 / Roadmap

- 适配 HyperOS 4<br>HyperOS 4 support is planned

## 下载与支持 / Downloads & Support

- [一些构建经验](BUILD-GUIDE.md)（中文）<br>[Build guide](BUILD-GUIDE.md) (Chinese)
- 预编译镜像：[Releases](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/releases)<br>Prebuilt images: [Releases](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/releases)
- Releases 页面 tag 版本规则：例行更新累加版本号第三位，功能改进直接提升第二位，比如 v1.2.6 » v1.3<br>Release tag versioning: routine updates bump the third version digit, feature improvements bump the second (e.g. v1.2.6 » v1.3)
- 问题反馈：请携带内核日志开 [issue](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/issues)<br>Bug reports: open an [issue](https://github.com/omajili-manbu/Xiaomi_Rodin_Kernel_Enhance/issues) with kernel logs attached
- 如果你觉得这个项目不错，欢迎点个 Star 支持我！<br>If you like this project, please consider giving it a Star to support me!

## 致谢 / Acknowledgements

- [MiCode/Xiaomi_Kernel_OpenSource](https://github.com/MiCode/Xiaomi_Kernel_OpenSource) — rodin 官方内核源码（`bsp-rodin-v-oss`）<br>official rodin kernel source (`bsp-rodin-v-oss`)
- [SukiSU-Ultra](https://github.com/SukiSU-Ultra/SukiSU-Ultra) / [KernelSU](https://github.com/tiann/KernelSU) — Root 方案<br>root solution
- [SuSFS](https://gitlab.com/simonpunk/susfs4ksu) — Root 隐藏<br>root hiding
- [Baseband-guard](https://github.com/vc-teahouse/Baseband-guard) — 防格机<br>brick protection
- [Linux-Patches](https://gitlab.com/xanmod/linux-patches) — BBRv3 补丁<br>BBRv3 patches
- AOSP `android15-6.6` / 上游 Linux 6.6 LTS<br>AOSP `android15-6.6` / upstream Linux 6.6 LTS

## 许可证 / License

本仓库遵循 **GPL-2.0**，与 Linux 内核及其上游源码保持一致，详见 [LICENSES](LICENSES)。
<br>This repository is licensed under **GPL-2.0**, following the Linux kernel and the upstream sources it is based on. See [LICENSES](LICENSES) for details.
