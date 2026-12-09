# =========================================================
#  VERIFICACION DEL ENTORNO - Agencia Web IA
#  Ejecutar con:  .\verificar-entorno.ps1
#  No instala nada. Solo comprueba que todo este listo.
# =========================================================

Write-Host ""
Write-Host "  VERIFICACION DEL ENTORNO - Agencia Web IA" -ForegroundColor Cyan
Write-Host "  =========================================" -ForegroundColor Cyan
Write-Host ""

$proyecto = 'C:\Users\Usuario\agencia-web'
$venvPy   = Join-Path $proyecto '.venv\Scripts\python.exe'
$fallos   = 0

function Revisar {
    param(
        [string]   $Nombre,
        [string]   $Ejecutable,
        [string[]] $Argumentos = @('--version')
    )

    $ruta = $Ejecutable
    if (-not (Test-Path $ruta)) {
        $cmd = Get-Command $Ejecutable -ErrorAction SilentlyContinue
        if (-not $cmd) {
            Write-Host ("  [FALTA] {0,-24} no encontrado" -f $Nombre) -ForegroundColor Red
            $script:fallos++
            return
        }
        $ruta = $cmd.Source
    }

    try {
        $salida = (& $ruta @Argumentos 2>&1 | Select-Object -First 1)
    } catch {
        $salida = ''
    }

    if ($salida) {
        Write-Host ("  [ OK  ] {0,-24} {1}" -f $Nombre, $salida) -ForegroundColor Green
    } else {
        Write-Host ("  [FALTA] {0,-24} respondio vacio" -f $Nombre) -ForegroundColor Red
        $script:fallos++
    }
}

# --- Programas ---
Revisar 'Python (entorno)' $venvPy
Revisar 'pip (entorno)'    $venvPy @('-m','pip','--version')
Revisar 'Node.js'          'node'
Revisar 'npm'              'npm'
Revisar 'Git'              'git'
Revisar 'VS Code'          'code'

# --- Carpetas ---
Write-Host ""
if (Test-Path $proyecto) {
    Write-Host ("  [ OK  ] {0,-24} {1}" -f 'Carpeta proyecto', $proyecto) -ForegroundColor Green
} else {
    Write-Host ("  [FALTA] {0,-24} {1}" -f 'Carpeta proyecto', $proyecto) -ForegroundColor Red
    $fallos++
}

# --- Disco ---
$libre = [math]::Round((Get-PSDrive C).Free / 1GB, 1)
if ($libre -ge 10) {
    Write-Host ("  [ OK  ] {0,-24} {1} GB libres" -f 'Disco C:', $libre) -ForegroundColor Green
} else {
    Write-Host ("  [AVISO] {0,-24} solo {1} GB libres" -f 'Disco C:', $libre) -ForegroundColor Yellow
}

# --- Resumen ---
Write-Host ""
if ($fallos -eq 0) {
    Write-Host "  RESULTADO: entorno listo. Puedes continuar." -ForegroundColor Green
    Write-Host ""
    exit 0
} else {
    Write-Host ("  RESULTADO: {0} problema(s). Revisa los [FALTA]." -f $fallos) -ForegroundColor Red
    Write-Host ""
    exit 1
}
