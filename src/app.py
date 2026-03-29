import os
import sys
import asyncio
import subprocess
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
import uvicorn

app = FastAPI(title="Sistema de Scraping Ambiental")

# Directorio base: la carpeta donde vive este archivo (src/)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Referencia global al proceso de scraping en ejecución
scraping_process: subprocess.Popen = None


# ──────────────────────────────────────────────────────────────────────────────
# RUTA PRINCIPAL: sirve la interfaz web al cliente
# ──────────────────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# ──────────────────────────────────────────────────────────────────────────────
# ENDPOINT: detener el proceso desde el botón "Detener"
# ──────────────────────────────────────────────────────────────────────────────
@app.post("/stop")
async def stop_scraping():
    global scraping_process
    if scraping_process and scraping_process.poll() is None:
        scraping_process.terminate()
        try:
            scraping_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            scraping_process.kill()
        return {"stopped": True, "message": "Proceso detenido correctamente"}
    return {"stopped": False, "message": "No hay proceso activo en este momento"}


# ──────────────────────────────────────────────────────────────────────────────
# WEBSOCKET: canal de comunicación en tiempo real con el navegador
# Recibe "start" del cliente → corre main.py → transmite cada línea de log
# ──────────────────────────────────────────────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    global scraping_process
    await websocket.accept()

    try:
        # Verificar si ya hay un proceso corriendo
        if scraping_process and scraping_process.poll() is None:
            await websocket.send_json({
                "type": "error",
                "message": "Ya hay un proceso de scraping en ejecución. Espera a que termine o detén el proceso actual."
            })
            await websocket.close()
            return

        # Esperar que el cliente envíe la señal "start"
        msg = await websocket.receive_text()
        if msg != "start":
            await websocket.close()
            return

        # ── Iniciar main.py como subproceso ──────────────────────────────────
        # PYTHONIOENCODING=utf-8 es clave en Windows: evita el UnicodeEncodeError
        # cuando main.py imprime emojis y la consola usa cp1252 por defecto.
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"   # activa UTF-8 mode en Python 3.7+

        # -u: sin buffer → las líneas llegan en tiempo real (sin esperar)
        scraping_process = subprocess.Popen(
            [sys.executable, "-u", "main.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,   # captura también los errores
            cwd=BASE_DIR,               # ejecutar desde la carpeta src/
            encoding="utf-8",
            errors="replace",           # evita crashes por caracteres especiales
            bufsize=1,
            env=env,                    # pasar el entorno con UTF-8 forzado
        )

        await websocket.send_json({"type": "status", "message": "started"})

        loop = asyncio.get_event_loop()

        # ── Leer y retransmitir cada línea ───────────────────────────────────
        while True:
            # run_in_executor evita bloquear el servidor mientras espera una línea
            line = await loop.run_in_executor(None, scraping_process.stdout.readline)

            if line == "":
                # El proceso cerró su salida → terminó
                break

            await websocket.send_json({
                "type": "log",
                "message": line.rstrip("\n")
            })

        # ── Esperar que el proceso finalice y revisar código de salida ────────
        await loop.run_in_executor(None, scraping_process.wait)
        exit_code = scraping_process.returncode

        if exit_code == 0:
            await websocket.send_json({"type": "status", "message": "finished"})
        else:
            await websocket.send_json({
                "type": "status",
                "message": "error",
                "code": exit_code
            })

    except WebSocketDisconnect:
        # Si el cliente cierra el navegador, terminar el proceso limpiamente
        if scraping_process and scraping_process.poll() is None:
            scraping_process.terminate()

    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass


# ──────────────────────────────────────────────────────────────────────────────
# PUNTO DE ENTRADA: python app.py
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=False)