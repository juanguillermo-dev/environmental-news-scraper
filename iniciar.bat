@echo off
title Sistema de Noticias Ambientales
color 0A
cls

echo.
echo  ============================================================
echo   🌿  SISTEMA DE SCRAPING DE NOTICIAS AMBIENTALES CON IA
echo  ============================================================
echo.
echo   Iniciando el servidor... Por favor espera unos segundos.
echo.
echo   Cuando veas el mensaje "Application startup complete.",
echo   abre tu navegador y ve a:
echo.
echo        http://localhost:8000
echo.
echo   Para cerrar el programa, cierra esta ventana.
echo  ============================================================
echo.

:: Cambiar al directorio donde está este archivo .bat
cd /d "%~dp0"

:: Entrar a la carpeta src donde está app.py
cd src

:: Verificar que Python este instalado
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo.
    echo  ERROR: Python no esta instalado o no esta en el PATH.
    echo  Instala Python desde https://www.python.org/downloads/
    echo  y marca "Add Python to PATH" durante la instalacion.
    echo.
    pause
    exit /b 1
)

:: Instalar dependencias automaticamente si faltan
echo  Verificando dependencias...
python -m pip install fastapi uvicorn jinja2 --quiet --disable-pip-version-check
echo  Dependencias listas.
echo.

:: Usar "python -m uvicorn" en lugar de "uvicorn" directamente
:: Esto funciona siempre en Windows aunque uvicorn no este en el PATH
python -m uvicorn app:app --host 0.0.0.0 --port 8000

if %ERRORLEVEL% neq 0 (
    echo.
    echo  ERROR: No se pudo iniciar el servidor.
    echo  Revisa los mensajes de arriba para mas detalles.
    echo.
)

pause