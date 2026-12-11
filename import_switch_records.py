import hashlib
import json
import pathlib
import shutil

ROOT = pathlib.Path(r"J:\6209e33a1e2f044f985e059d72c07f8d\LightTouch_nx")
OUT = ROOT / "switch-records"

SOURCE = [
    ("records-32g-jb", "32g", "iPod Touch 4G 6.1.6 (32G)"),
    ("records-64g-jb", "64g", "iPod Touch 4G 6.1.6 (64G)"),
]


def import_record(src_dir: pathlib.Path, storage: str, name: str) -> pathlib.Path:
    lock = (src_dir / "device.lock.json").read_bytes()
    record_id = hashlib.sha256(lock).hexdigest()[:32]

    dst = OUT / record_id
    if dst.exists():
        shutil.rmtree(dst)
    (dst / "base").mkdir(parents=True)
    (dst / "state").mkdir(parents=True)

    for item in src_dir.iterdir():
        if item.name == "nand":
            shutil.move(str(item), str(dst / "base" / "nand"))
        elif item.suffix == ".bin":
            shutil.move(str(item), str(dst / "base" / item.name))
        else:
            shutil.copy2(item, dst / item.name)

    # the machine writes its private NOR copy here
    nor = dst / "base" / "nor.bin"
    if nor.exists():
        shutil.copy2(nor, dst / "state" / "nor.bin")

    meta = {
        "schema": 1,
        "id": record_id,
        "name": name,
        "board": "n81ap",
        "build": "10B500",
        "storage": storage,
    }
    (dst / "record.json").write_text(json.dumps(meta), encoding="utf-8")
    return dst


def total_bytes(p: pathlib.Path) -> int:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for folder, storage, name in SOURCE:
        src = ROOT / folder
        if not src.is_dir():
            print(f"skip {folder}: missing")
            continue
        dst = import_record(src, storage, name)
        lock = json.loads((dst / "device.lock.json").read_text(encoding="utf-8", errors="ignore"))
        nand = dst / "base" / "nand" / "nand.qcow2"
        print(
            f"{dst.name}  storage={lock.get('storage')}  "
            f"nand={'%.1f GiB' % (nand.stat().st_size / 2**30) if nand.exists() else 'missing'}  "
            f"files={sum(1 for _ in dst.rglob('*') if _.is_file())}  "
            f"bytes={total_bytes(dst) / 2**20:.0f} MiB"
        )
