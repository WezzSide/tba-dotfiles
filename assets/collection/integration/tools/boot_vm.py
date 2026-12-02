#!/usr/bin/env python3
"""Start a named offline smoke-test VM with an ISO and private firmware variables."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

FIRMWARE = Path("/usr/share/OVMF")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("--mode", choices=("bios", "uefi", "secure"), required=True)
    parser.add_argument("--memory", type=int, default=2304)
    parser.add_argument("--install-disk", action="store_true", help="Create this VM's disposable qcow2")
    parser.add_argument("--disk-gib", type=int, default=64)
    args = parser.parse_args()
    iso = args.iso.resolve(strict=True)
    if not iso.is_file() or iso.suffix != ".iso":
        parser.error("An ISO regular file is required")
    run = args.run.absolute()
    run.mkdir(parents=True, exist_ok=False)
    options = ["qemu-system-x86_64", "-enable-kvm", "-machine", "q35,smm=on" if args.mode == "secure" else "q35",
               "-cpu", "host", "-smp", "2", "-m", str(args.memory), "-nic", "none",
               "-display", "none", "-usb", "-device", "usb-tablet", "-serial", "file:serial.log",
               "-qmp", "unix:monitor.sock,server=on,wait=off", "-boot", "order=c,once=d,menu=on", "-cdrom", str(iso)]
    if args.mode != "bios":
        secure = args.mode == "secure"
        code = FIRMWARE / ("OVMF_CODE_4M.secboot.fd" if secure else "OVMF_CODE_4M.fd")
        variables = FIRMWARE / ("OVMF_VARS_4M.ms.fd" if secure else "OVMF_VARS_4M.fd")
        shutil.copyfile(variables, run / "vars.fd")
        if secure:
            options += ["-global", "driver=cfi.pflash01,property=secure,value=on"]
        options += ["-drive", f"if=pflash,format=raw,readonly=on,file={code}",
                    "-drive", "if=pflash,format=raw,file=vars.fd"]
    if args.install_disk:
        subprocess.run(["qemu-img", "create", "-f", "qcow2", "installer.qcow2", f"{args.disk_gib}G"], cwd=run, check=True)
        options += ["-drive", "file=installer.qcow2,if=virtio,format=qcow2"]
    (run / "qemu-command.json").write_text(json.dumps(options, indent=2) + "\n")
    subprocess.run(options, cwd=run, check=True)


if __name__ == "__main__":
    main()
