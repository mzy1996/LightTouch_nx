# LightTouch_nx 记录生成工具

为 **Switch 版 LightTouch（`LightTouch_nx`）** 生成"设备记录"的工具：被模拟的
iPod touch 4G（N81 / iOS 6.1.6 / 10B500）镜像包、NAND 几何，以及本仓库新增的
**32 GB 与 64 GB** 容量变体。

本仓库**只包含记录生成侧**的内容：我们改动的 firmware kit 源码与辅助脚本。
模拟器引擎本身不在这里。

## 对 firmware kit 的改动

上游 LightTouch 的 firmware kit 只生成 16 GB 记录。这里的改动新增两种更大的
NAND 颗粒，与真机对外报告的容量一致：

| 容量 | 型号 | `blocks_per_ce` | 导出扇区数 |
|---|---|---|---|
| 16 GB | K48 16G（MC540） | 4096 | 3 925 449 |
| 32 GB | K48 32G（MC544） | 8192 | 7 867 134 |
| 64 GB | K48 64G（MC547） | 16384 | 15 750 504 |

文件（路径与上游 crate 一致）：

- `crates/lighttouch-firmware/src/k48nand.rs` —— `k48_with_32gb()`、
  `k48_with_64gb()`、`known()`、`for_storage()`
- `crates/lighttouch-firmware/src/k48_recipe.rs` —— 容量门控
  （`"16g" | "32g" | "64g"`）、型号 `MC544` / `MC547`、按所选几何写出
  `kboot.bin` / `kboot-restore.bin`
- `crates/lighttouch-firmware/src/kboot.rs` —— `nand_props()`、`fill_dt()`、
  `*_with_nand()` 变体
- `crates/lighttouch-firmware/src/kboot_tests.rs` —— 几何测试
- `crates/lighttouch-firmware/src/bin/firmwarekit.rs` —— `create` 与
  `k48-build` 的 `--storage 16g|32g|64g`

## 构建工具

```sh
# 在上游 LightTouch 源码树里，用本仓库的文件替换对应文件后：
cargo build --release --bin firmwarekit
```

## 生成记录

```sh
firmwarekit create \
  --catalog Portable/firmware/firmware-catalog.json --id n81ap-10B500 \
  --ipsw /path/to/iPod4,1_6.1.6_10B500_Restore.ipsw \
  --out records-32g --storage 32g \
  [--jailbreak]            # 可选：Cydia + Substrate + afc2
```

`--jailbreak` 需要 Legacy iOS Kit 的三个资源（`freeze.tar.gz`、
`cydiasubstrate.tar`、`cydiahttpatch.tar`）。把 `--cache` 指向一个目录，使其
**父目录**下存在 `Jailbreak/` 且内含这三个文件，即可复用本地缓存而不联网。

## 导入到 Switch

`import_switch_records.py` 把 firmware kit 的输出目录整理成
`sdmc:/switch/LightTouch_nx/records/<id>/` 需要的布局：

```
<id>/record.json          # 前端列表显示用的 name/board/build/storage
<id>/device.lock.json
<id>/identity.json
<id>/base/kboot.bin
<id>/base/nor.bin
<id>/base/nand/{nand.qcow2,geometry.json}
<id>/state/nor.bin        # 引擎可写的 NOR 副本
```

```sh
python3 import_switch_records.py      # 先改文件顶部的 SOURCE
```

`recreate_jailbreak_records.sh` 给出了越狱版 32 GB / 64 GB 记录使用的完整
`firmwarekit create` 命令（含缓存复用）。

## 说明

- 32 GB / 64 GB 已在 iOS 侧验证：内核会输出
  `AppleNANDFTL::_publishServices: Creating block device of 7871344 sectors`
  （32 GB）与 `15750504`（64 GB），VFL/YaFTL/FTL 均报 OK。
- 生成记录时，keybag 与 seal 两个 one-shot 需要 Windows 版引擎 DLL；那属于
  模拟器侧，不在本仓库。

## 越狱资源（Jailbreak/）

仓库内 `Jailbreak/` 目录放置了 `--jailbreak` 需要的三个资源，便于离线生成记录：

| 文件 | 大小 | 用途 |
|---|---|---|
| `freeze.tar.gz` | 8.2 MB | saurik 的 Cydia bootstrap（Cydia 1.1.30、apt、dpkg、bash 等） |
| `cydiasubstrate.tar` | 130 KB | MobileSubstrate 0.9.7114 及其 Safe Mode 插件 |
| `cydiahttpatch.tar` | 120 KB | Cydia HTTPatch（3.x 的 TLS 兼容补丁，6.x 一般用不到） |

使用方式：把它们放在某目录 `X/Jailbreak/` 下，然后让 `firmwarekit create` 的
`--cache` 指向 `X` 的子目录（`--cache X/ipsw-cache`），即可命中本地缓存、不联网。

`recreate_jailbreak_records.sh` 就是按这个约定写的。
