"""Preparación reproducible con Python 3.13 y Node 22."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT=Path(__file__).parent.resolve()
BACK=ROOT/"back"
WIN=os.name=="nt"
ENV=BACK/".venv"
PY=ENV/("Scripts/python.exe" if WIN else "bin/python")
NPM="npm.cmd" if WIN else "npm"

def run(*args,folder=BACK):
    subprocess.run(args,cwd=folder,check=True)

def gpu_supported():
    cli=shutil.which("nvidia-smi")
    if not cli:return False
    info=subprocess.run([cli],capture_output=True,timeout=12,text=True,errors="replace")
    return info.returncode==0 and "CUDA Version: 13" in info.stdout

if __name__=="__main__":
    if sys.version_info[:2]!=(3,13):raise SystemExit("Ejecuta con Python 3.13.")
    gpu="--gpu" in sys.argv or ("--cpu" not in sys.argv and gpu_supported())
    dev="--dev" in sys.argv
    if not PY.exists():run(sys.executable,"-m","venv","--without-pip",ENV)
    if subprocess.run([PY,"-m","pip","--version"],cwd=BACK).returncode:run(PY,"-m","ensurepip","--upgrade")
    run(PY,"-m","pip","install","uv==0.14.0")
    uv=ENV/("Scripts/uv.exe" if WIN else "bin/uv")
    mode="gpu.txt" if gpu else "requirements.txt"
    print("Preparando",mode,flush=True)
    req=[mode]
    if dev:
        if gpu:
            dev_file=ENV/"dev-gpu.txt"
            dev_file.write_text("\n".join(line for line in (BACK/"dev.txt").read_text().splitlines() if not line.startswith("onnxruntime==")),encoding="utf-8")
            req.append(str(dev_file))
        else:req.append("dev.txt")
    opposite="onnxruntime" if gpu else "onnxruntime-gpu"
    if subprocess.run([uv,"pip","show",opposite],cwd=BACK,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
        run(uv,"pip","uninstall",opposite)
    run(uv,"pip","install",*[i for name in req for i in ("-r",name)])
    run(uv,"pip","check")
    run(PY,"assets.py",*(["--tests"] if dev else []))
    run(NPM,"ci","--no-fund",folder=ROOT/"front")
    run(NPM,"run","build",folder=ROOT/"front")
    print("Instalación terminada. Ejecuta python start.py")
