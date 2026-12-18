"""El servidor local sirve la compilación de React y la API en el mismo origen."""
from pathlib import Path
import os
import sys
import subprocess

ROOT=Path(__file__).resolve().parent
BACK=ROOT/"back"

if __name__=="__main__":
    py=BACK/".venv"/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    if not py.is_file() or not (ROOT/"front/dist/index.html").exists():
        raise SystemExit("Ejecuta primero python install.py")
    cmd=[str(py),"-m","uvicorn","app.bootstrap.factory:create","--factory","--app-dir","src","--host","127.0.0.1","--port","8000","--ws-max-queue","1","--ws-max-size","8388608","--no-access-log"]
    if "--background" in sys.argv:
        log=ROOT/".local"
        log.mkdir(exist_ok=True)
        flags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0
        with (log/"server.log").open("ab") as out:
            proc=subprocess.Popen(cmd,cwd=BACK,stdin=subprocess.DEVNULL,stdout=out,stderr=out,creationflags=flags,start_new_session=os.name!="nt")
        print(f"Proceso {proc.pid}. Registro en .local/server.log")
    else:
        os.chdir(BACK)
        os.execv(py,cmd)
