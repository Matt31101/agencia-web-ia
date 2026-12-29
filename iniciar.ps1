# Arranca Agencia Web IA en Windows con un doble clic en iniciar.bat.
# Instala lo necesario la primera vez, abre el backend y el frontend.

param([switch]$NoBrowser)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

function Escribir-Paso([string]$Texto) {
    Write-Host ""
    Write-Host ("==> " + $Texto) -ForegroundColor Cyan
}

function Puerto-Ocupado([int]$Puerto) {
    try {
        return [bool](Get-NetTCPConnection -LocalPort $Puerto -State Listen -ErrorAction SilentlyContinue)
    } catch {
        return $false
    }
}

try {
    Write-Host ""
    Write-Host "  AGENCIA WEB IA - Inicio rapido" -ForegroundColor Green
    Write-Host "  ==============================" -ForegroundColor Green

    $py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $py)) {
        Escribir-Paso 'Creando entorno de Python (.venv)...'
        $creado = $false
        if (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3 -m venv .venv
            if ($LASTEXITCODE -eq 0) { $creado = $true }
        }
        if (-not $creado -and (Get-Command python -ErrorAction SilentlyContinue)) {
            & python -m venv .venv
            if ($LASTEXITCODE -eq 0) { $creado = $true }
        }
        if (-not (Test-Path -LiteralPath $py)) {
            throw 'No se encontro Python 3. Instalalo desde https://www.python.org/downloads/ y marca "Add Python to PATH".'
        }
    }

    Escribir-Paso 'Instalando dependencias del backend (solo la primera vez tarda)...'
    & $py -m pip install --disable-pip-version-check --quiet -r (Join-Path $PSScriptRoot 'backend\requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'No se pudieron instalar las dependencias de Python.' }

    $envPath = Join-Path $PSScriptRoot 'backend\.env'
    if (-not (Test-Path -LiteralPath $envPath)) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'backend\.env.example') -Destination $envPath
        Write-Host '  Se creo backend\.env (las claves son opcionales).' -ForegroundColor DarkGray
    }

    if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
        throw 'No se encontro Node.js/npm. Instala Node.js 24 desde https://nodejs.org/'
    }
    if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'frontend\node_modules'))) {
        Escribir-Paso 'Instalando dependencias del frontend (npm install)...'
        Push-Location -LiteralPath (Join-Path $PSScriptRoot 'frontend')
        try {
            & npm install
            if ($LASTEXITCODE -ne 0) { throw 'No se pudo ejecutar npm install.' }
        } finally {
            Pop-Location
        }
    }

    $inicioBackend = -not (Puerto-Ocupado 8000)
    if ($inicioBackend) {
        Escribir-Paso 'Arrancando el backend en una ventana nueva...'
        $backendDir = Join-Path $PSScriptRoot 'backend'
        Start-Process -FilePath $py -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--reload', '--host', '127.0.0.1', '--port', '8000') -WorkingDirectory $backendDir
    } else {
        Write-Host '  El backend ya esta corriendo en el puerto 8000; no se abre otro.' -ForegroundColor Yellow
    }

    $inicioFrontend = -not (Puerto-Ocupado 5173)
    if ($inicioFrontend) {
        Escribir-Paso 'Arrancando el frontend en una ventana nueva...'
        $frontendDir = Join-Path $PSScriptRoot 'frontend'
        $comando = "Set-Location -LiteralPath '$frontendDir'; npm run dev"
        Start-Process -FilePath 'powershell.exe' -ArgumentList @('-NoExit', '-NoProfile', '-Command', $comando)
    } else {
        Write-Host '  El frontend ya esta corriendo en el puerto 5173; no se abre otro.' -ForegroundColor Yellow
    }

    Start-Sleep -Seconds 4
    if (-not $NoBrowser) {
        Start-Process 'http://localhost:5173'
    }
    Write-Host ""
    Write-Host "Listo. La app deberia abrirse en http://localhost:5173" -ForegroundColor Green
    Write-Host "Si no abre, espera unos segundos y recarga la pagina." -ForegroundColor Gray
    Write-Host "Para detenerla, cerra las dos ventanas nuevas (backend y frontend)." -ForegroundColor Gray
    Write-Host ""
} catch {
    Write-Host ""
    Write-Host ("ERROR: " + $_.Exception.Message) -ForegroundColor Red
    Write-Host ""
    Read-Host 'Presiona Enter para cerrar'
    exit 1
}
