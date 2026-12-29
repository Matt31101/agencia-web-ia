# =========================================================
#  PRUEBA AUTOMATICA - SOLO DATOS REALES
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  Ejecutar:  .\pruebas\prueba-ocultar-prueba.ps1
# =========================================================

$base = 'http://127.0.0.1:8000'
$fallos = 0
$total = 0

function Pedir {
    param($Metodo, $Ruta, $Cuerpo)
    $params = @{
        Uri             = "$base$Ruta"
        Method          = $Metodo
        TimeoutSec      = 30
        UseBasicParsing = $true
    }
    if ($Cuerpo) {
        $params.Body = [Text.Encoding]::UTF8.GetBytes($Cuerpo)
        $params.ContentType = 'application/json; charset=utf-8'
    }
    try {
        $r = Invoke-WebRequest @params
        [pscustomobject]@{ Codigo = [int]$r.StatusCode; Cuerpo = ($r.Content | ConvertFrom-Json) }
    } catch {
        [pscustomobject]@{ Codigo = 0; Cuerpo = $null }
    }
}

function Comprobar {
    param([string]$Descripcion, [bool]$Condicion, [string]$Detalle = '')
    $script:total++
    if ($Condicion) {
        Write-Host ("  [ OK  ] " + $Descripcion) -ForegroundColor Green
    } else {
        $script:fallos++
        Write-Host ("  [FALLO] " + $Descripcion) -ForegroundColor Red
        if ($Detalle) { Write-Host ("          " + $Detalle) -ForegroundColor DarkYellow }
    }
}

Write-Host ""
Write-Host "  PRUEBA SOLO DATOS REALES" -ForegroundColor Cyan
Write-Host "  ========================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

$salud = Pedir 'GET' '/api/salud'
$todos = Pedir 'GET' '/api/negocios?limite=500'
$reales = Pedir 'GET' '/api/negocios?limite=500&incluir_prueba=false'
$prueba = @($todos.Cuerpo | Where-Object { $_.fuente -in @('ejemplo', 'simulacion') })
$sinCoordenadas = @($todos.Cuerpo | Where-Object { $null -eq $_.latitud -or $null -eq $_.longitud })

Comprobar 'La base tiene solo 83 negocios reales' ($salud.Cuerpo.negocios -eq 83) "negocios=$($salud.Cuerpo.negocios)"
Comprobar 'No quedan negocios de ejemplo ni simulacion' ($prueba.Count -eq 0) "prueba=$($prueba.Count)"
Comprobar 'Todos los negocios tienen coordenadas reales' ($sinCoordenadas.Count -eq 0) "sin_coords=$($sinCoordenadas.Count)"
Comprobar 'La lista completa coincide con la base' (@($todos.Cuerpo).Count -eq 83) "total=$(@($todos.Cuerpo).Count)"
Comprobar 'La lista filtrada tambien da 83 (no hay prueba)' (@($reales.Cuerpo).Count -eq 83) "reales=$(@($reales.Cuerpo).Count)"

$prospectosTodos = Pedir 'GET' '/api/prospectos?incluir_prueba=true'
$prospectosReales = Pedir 'GET' '/api/prospectos?incluir_prueba=false'
$prospectosPrueba = @($prospectosTodos.Cuerpo | Where-Object { $_.negocio.fuente -in @('ejemplo', 'simulacion') })
Comprobar 'Los prospectos son solo de negocios reales' ($prospectosPrueba.Count -eq 0) "prueba=$($prospectosPrueba.Count)"
Comprobar 'Hay 83 prospectos reales' (@($prospectosReales.Cuerpo).Count -eq 83) "reales=$(@($prospectosReales.Cuerpo).Count)"

$config = Pedir 'GET' '/api/prospectos/estados'
$estadosLegacy = @($config.Cuerpo.estados | Where-Object { $_ -in @('analizado', 'propuesta_generada') })
$prospectosLegacy = @($prospectosReales.Cuerpo | Where-Object { $_.estado -in @('analizado', 'propuesta_generada') })
Comprobar 'Los estados de la API ya no incluyen analizado ni propuesta_generada' ($estadosLegacy.Count -eq 0) "legacy=$($estadosLegacy -join ',')"
Comprobar 'Los estados visibles son 5' (@($config.Cuerpo.estados).Count -eq 5) "estados=$($config.Cuerpo.estados -join ',')"
Comprobar 'Ningun prospecto queda en estados legacy' ($prospectosLegacy.Count -eq 0) "legacy=$($prospectosLegacy.Count)"

$resumen = Pedir 'GET' '/api/dashboard/resumen'
Comprobar 'El panel cuenta 83 negocios reales' ($resumen.Cuerpo.negocios_total -eq 83) "total=$($resumen.Cuerpo.negocios_total)"
$sumaEstados = 0
foreach ($prop in $resumen.Cuerpo.prospectos_por_estado.PSObject.Properties) { $sumaEstados += [int]$prop.Value }
Comprobar 'La suma de estados del panel da 83' ($sumaEstados -eq 83) "suma=$sumaEstados"
Comprobar 'No quedan paginas demo generadas' ($resumen.Cuerpo.paginas_generadas -eq 0) "paginas=$($resumen.Cuerpo.paginas_generadas)"
$propuestas = Pedir 'GET' '/api/propuestas/estado'
Comprobar 'No quedan propuestas generadas guardadas' ($propuestas.Cuerpo.total -eq 0) "propuestas=$($propuestas.Cuerpo.total)"

Write-Host ""
if ($fallos -eq 0) {
    Write-Host ("  RESULTADO: " + $total + "/" + $total + " pruebas correctas.") -ForegroundColor Green
    Write-Host ""
    exit 0
} else {
    Write-Host ("  RESULTADO: " + $fallos + " de " + $total + " pruebas fallaron.") -ForegroundColor Red
    Write-Host ""
    exit 1
}
