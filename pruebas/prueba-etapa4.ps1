# =========================================================
#  PRUEBA AUTOMATICA - ETAPA 4 (buscador de negocios)
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  Ejecutar:  .\pruebas\prueba-etapa4.ps1
# =========================================================

$base = 'http://127.0.0.1:8000'
$fallos = 0
$total = 0
$omitidas = 0

function Pedir {
    param($Metodo, $Ruta, $Cuerpo)
    $params = @{
        Uri             = "$base$Ruta"
        Method          = $Metodo
        TimeoutSec      = 180
        UseBasicParsing = $true
    }
    if ($Cuerpo) {
        $params.Body = [Text.Encoding]::UTF8.GetBytes($Cuerpo)
        $params.ContentType = 'application/json; charset=utf-8'
    }
    try {
        $r = Invoke-WebRequest @params
        $obj = $null
        if ($r.Content) { $obj = $r.Content | ConvertFrom-Json }
        [pscustomobject]@{ Codigo = [int]$r.StatusCode; Cuerpo = $obj }
    } catch {
        $resp = $_.Exception.Response
        $codigo = 0
        if ($resp) { $codigo = [int]$resp.StatusCode }
        $obj = $null
        if ($_.ErrorDetails.Message) {
            try { $obj = $_.ErrorDetails.Message | ConvertFrom-Json } catch { }
        }
        [pscustomobject]@{ Codigo = $codigo; Cuerpo = $obj }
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
Write-Host "  PRUEBA ETAPA 4 - Buscador de negocios" -ForegroundColor Cyan
Write-Host "  =====================================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

# --- 1. Catalogo de categorias ---
$cats = Pedir 'GET' '/api/busqueda/categorias'
Comprobar 'Hay al menos 20 categorias' ($cats.Codigo -eq 200 -and @($cats.Cuerpo.categorias).Count -ge 20) "cantidad=$(@($cats.Cuerpo.categorias).Count)"
Comprobar 'Existe la categoria Restaurante' (@($cats.Cuerpo.categorias) -contains 'Restaurante')

# --- 2. Modo simulacion ---
$antes = Pedir 'GET' '/api/negocios?limite=500'
$cantidadAntes = @($antes.Cuerpo).Count

$cuerpoSim = '{"ciudad":"Buenos Aires","barrio":"Palermo","categoria":"Gimnasio","radio_km":1,"cantidad":5,"simular":true}'
$sim1 = Pedir 'POST' '/api/busqueda' $cuerpoSim
Comprobar 'La simulacion devuelve modo "simulacion"' ($sim1.Cuerpo.modo -eq 'simulacion') "modo=$($sim1.Cuerpo.modo)"
Comprobar 'La simulacion encuentra negocios' ($sim1.Cuerpo.encontrados -eq 5) "encontrados=$($sim1.Cuerpo.encontrados)"

$sim2 = Pedir 'POST' '/api/busqueda' $cuerpoSim
Comprobar 'Repetir la simulacion no duplica (5 duplicados, 0 nuevos)' ($sim2.Cuerpo.nuevos -eq 0 -and $sim2.Cuerpo.duplicados -eq 5) "nuevos=$($sim2.Cuerpo.nuevos) duplicados=$($sim2.Cuerpo.duplicados)"

$despues = Pedir 'GET' '/api/negocios?limite=500'
$cantidadDespues = @($despues.Cuerpo).Count
$delta = $cantidadDespues - $cantidadAntes
Comprobar 'Los negocios simulados quedaron guardados una sola vez' ($delta -eq [int]$sim1.Cuerpo.nuevos) "antes=$cantidadAntes despues=$cantidadDespues nuevos=$($sim1.Cuerpo.nuevos)"

# --- 3. Validacion de datos ---
$malo = Pedir 'POST' '/api/busqueda' '{"ciudad":"Buenos Aires","categoria":"Restaurante","radio_km":0,"cantidad":10}'
Comprobar 'Un radio de 0 km es rechazado (422)' ($malo.Codigo -eq 422) "Codigo: $($malo.Codigo)"

$excesivo = Pedir 'POST' '/api/busqueda' '{"ciudad":"Buenos Aires","categoria":"Restaurante","radio_km":50,"cantidad":500}'
Comprobar 'Un radio/cantidad exagerados son rechazados (422)' ($excesivo.Codigo -eq 422) "Codigo: $($excesivo.Codigo)"

# --- 4. Lugar inexistente (error controlado) ---
$lugarFalso = Pedir 'POST' '/api/busqueda' '{"ciudad":"Zzzqwertyuiop","barrio":"","categoria":"Restaurante","radio_km":1,"cantidad":5}'
Comprobar 'Un lugar inexistente da un error claro (502)' ($lugarFalso.Codigo -eq 502) "Codigo: $($lugarFalso.Codigo)"
if ($lugarFalso.Cuerpo.detail.mensaje) {
    Write-Host ("          mensaje: " + $lugarFalso.Cuerpo.detail.mensaje) -ForegroundColor DarkGray
}

# --- 5. Busqueda REAL en OpenStreetMap ---
Write-Host "          (consultando OpenStreetMap real, puede tardar...)" -ForegroundColor DarkGray
$real = Pedir 'POST' '/api/busqueda' '{"ciudad":"Buenos Aires","barrio":"Palermo","categoria":"Panadería","radio_km":0.5,"cantidad":3,"simular":false}'
$realOk = ($real.Codigo -eq 200 -and $real.Cuerpo.modo -eq 'openstreetmap')
if ($real.Codigo -eq 502) {
    $script:omitidas++
    Write-Host "  [OMITE] Busqueda real en OpenStreetMap: servidores saturados (servicio externo, no es un fallo del proyecto)" -ForegroundColor DarkYellow
    if ($real.Cuerpo.detail.mensaje) {
        Write-Host ("          mensaje: " + $real.Cuerpo.detail.mensaje) -ForegroundColor DarkGray
    }
} else {
    Comprobar 'Busqueda real en OpenStreetMap' $realOk "Codigo: $($real.Codigo)"
    if ($realOk) {
        Write-Host ("          encontrados=" + $real.Cuerpo.encontrados + " nuevos=" + $real.Cuerpo.nuevos + " duplicados=" + $real.Cuerpo.duplicados) -ForegroundColor DarkGray
        $sinNombre = @($real.Cuerpo.negocios | Where-Object { -not $_.nombre }).Count
        Comprobar 'Todos los resultados reales traen nombre' ($sinNombre -eq 0) "sin_nombre=$sinNombre"
    }
}

# --- Resumen ---
Write-Host ""
if ($fallos -eq 0) {
    $texto = "  RESULTADO: " + $total + "/" + $total + " pruebas correctas."
    if ($omitidas -gt 0) { $texto += "  ($omitidas omitida por servicio externo)" }
    Write-Host $texto -ForegroundColor Green
    Write-Host ""
    exit 0
} else {
    Write-Host ("  RESULTADO: " + $fallos + " de " + $total + " pruebas fallaron.") -ForegroundColor Red
    Write-Host ""
    exit 1
}
