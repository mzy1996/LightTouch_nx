# LightTouch_nx record tool

Tools for producing the **device records** that the Switch port of LightTouch
(`LightTouch_nx`) boots: the emulated iPod touch 4G (N81 / iOS 6.1.6 / 10B500)
image bundles, their NAND geometry, and — new here — the **32 GB and 64 GB**
storage variants.

This repository holds **only** the record-generation side: the firmware-kit
sources we changed plus the helper scripts. The emulator engine itself is not
included.

## What was added to the firmware kit

The upstream LightTouch firmware kit builds 16 GB records only. These changes
add the two larger NAND parts, matching what the retail devices report:

| Storage | Part | `blocks_per_ce` | Exported sectors |
|---|---|---|---|
| 16 GB | K48 16G (MC540) | 4096 | 3 925 449 |
| 32 GB | K48 32G (MC544) | 8192 | 7 867 134 |
| 64 GB | K48 64G (MC547) | 16384 | 15 750 504 |

Files (paths are as in the upstream crate):

- `crates/lighttouch-firmware/src/k48nand.rs` — `k48_with_32gb()`,
  `k48_with_64gb()`, `known()`, `for_storage()`
- `crates/lighttouch-firmware/src/k48_recipe.rs` — storage gate
  (`"16g" | "32g" | "64g"`), model numbers `MC544` / `MC547`,
  `kboot.bin` / `kboot-restore.bin` written with the chosen geometry
- `crates/lighttouch-firmware/src/kboot.rs` — `nand_props()`, `fill_dt()`,
  `*_with_nand()` variants
- `crates/lighttouch-firmware/src/kboot_tests.rs` — geometry tests
- `crates/lighttouch-firmware/src/bin/firmwarekit.rs` — `--storage 16g|32g|64g`
  for `create` and `k48-build`

## Building the tool

```sh
# from an upstream LightTouch checkout, replace the files above with these
cargo build --release --bin firmwarekit
```

## Producing a record

```sh
firmwarekit create \
  --catalog Portable/firmware/firmware-catalog.json --id n81ap-10B500 \
  --ipsw /path/to/iPod4,1_6.1.6_10B500_Restore.ipsw \
  --out records-32g --storage 32g \
  [--jailbreak]            # optional: Cydia + Substrate + afc2
```

`--jailbreak` needs the Legacy iOS Kit assets (`freeze.tar.gz`,
`cydiasubstrate.tar`, `cydiahttpatch.tar`). Point `--cache` at a directory whose
parent holds a `Jailbreak/` folder with those three files to reuse a local copy
instead of downloading them.

## Importing into the Switch

`import_switch_records.py` repacks a firmware-kit output directory into the
layout `sdmc:/switch/LightTouch_nx/records/<id>/` expects:

```
<id>/record.json          name/board/build/storage for the frontend list
<id>/device.lock.json
<id>/identity.json
<id>/base/kboot.bin
<id>/base/nor.bin
<id>/base/nand/{nand.qcow2,geometry.json}
<id>/state/nor.bin        the machine's writable NOR copy
```

```sh
python3 import_switch_records.py      # edit SOURCE at the top first
```

`recreate_jailbreak_records.sh` shows the exact `firmwarekit create` invocation
used for the jailbroken 32 GB / 64 GB records, including the cache reuse.

## Notes

- 32 GB / 64 GB were verified against iOS: the kernel publishes
  `AppleNANDFTL::_publishServices: Creating block device of 7871344 sectors`
  (32 GB) and `15750504` (64 GB), and VFL/YaFTL/FTL all report OK.
- Record generation needs a Windows DLL build of the engine for the keybag and
  seal one-shots; that build lives with the emulator, not here.

## Jailbreak assets (Jailbreak/)

The three files --jailbreak needs are bundled here so records can be produced offline:

| File | Size | Purpose |
|---|---|---|
| reeze.tar.gz | 8.2 MB | saurik's Cydia bootstrap (Cydia 1.1.30, apt, dpkg, bash, ...) |
| cydiasubstrate.tar | 130 KB | MobileSubstrate 0.9.7114 and its Safe Mode extension |
| cydiahttpatch.tar | 120 KB | Cydia HTTPatch (TLS shim for 3.x; 6.x normally ignores it) |

Usage: put them under X/Jailbreak/ and point irmwarekit create --cache at a
subdirectory of X (--cache X/ipsw-cache); the bootstrap then reuses the local
copies instead of downloading. ecreate_jailbreak_records.sh follows that layout.
