# =========================================================
#  PRUEBA AUTOMATICA - DATOS GRATIS (TomTom + Geoapify)
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  No llama a TomTom ni Geoapify si hay claves configuradas.
#  Ejecutar:  .\pruebas\prueba-datos-gratis.ps1
# =========================================================

$base = 'http://127.0.0.1:8000'
$fallos = 0
$total = 0
$omitidas = 0
$creados = @()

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
        $obj = $null
        $tipo = [string]$r.Headers['Content-Type']
        if ($r.Content -and $tipo -match 'application/json') {
            $obj = $r.Content | ConvertFrom-Json
        }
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
Write-Host "  PRUEBA DATOS GRATIS - TomTom + Geoapify" -ForegroundColor Cyan
Write-Host "  ======================================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

$ping = Pedir 'GET' '/api/ping'
Comprobar 'El ping informa si TomTom esta configurado' ($null -ne $ping.Cuerpo.PSObject.Properties['tomtom_configurado'])
Comprobar 'El ping informa si Geoapify esta configurado' ($null -ne $ping.Cuerpo.PSObject.Properties['geoapify_configurado'])
$tomtomListo = [bool]$ping.Cuerpo.tomtom_configurado
$geoapifyListo = [bool]$ping.Cuerpo.geoapify_configurado

$sufijo = Get-Date -Format 'HHmmssfff'
$nombre = "Prueba Gratis $sufijo"

try {
    $cuerpo = @{
        nombre    = $nombre
        categoria = 'Restaurante'
        direccion = "Calle Gratis $sufijo"
        ciudad    = 'Montevideo'
        barrio    = 'Pocitos'
        telefono  = ""
        fuente    = 'manual'
    } | ConvertTo-Json
    $alta = Pedir 'POST' '/api/negocios' $cuerpo
    Comprobar 'Crear negocio temporal devuelve 201' ($alta.Codigo -eq 201) "Codigo: $($alta.Codigo)"
    if ($alta.Codigo -ne 201) { throw 'No se pudo crear el negocio temporal' }
    $id = $alta.Cuerpo.id
    $creados += $id

    $detalle = Pedir 'GET' "/api/negocios/$id"
    Comprobar 'La ficha trae proveedor_datos vacio al inicio' ($detalle.Cuerpo.proveedor_datos -eq '')
    Comprobar 'La ficha trae correo_google vacio al inicio' ($detalle.Cuerpo.correo_google -eq '')

    if (-not $tomtomListo -and -not $geoapifyListo) {
        $sinClaves = Pedir 'POST' "/api/negocios/$id/datos-gratis"
        Comprobar 'Sin claves gratis, Actualizar datos gratis da 400' ($sinClaves.Codigo -eq 400) "Codigo: $($sinClaves.Codigo)"
        $textoError = [string]$sinClaves.Cuerpo.detail
        Comprobar 'El error menciona TOMTOM_API_KEY' ($textoError -match 'TOMTOM_API_KEY') "detalle=$textoError"
        Comprobar 'El error menciona GEOAPIFY_API_KEY' ($textoError -match 'GEOAPIFY_API_KEY') "detalle=$textoError"
    } else {
        $script:omitidas++
        Write-Host "  [OMITE] Llamada real a TomTom/Geoapify: hay clave configurada y no se gasta cuota en pruebas" -ForegroundColor DarkYellow
    }

    $inexistente = Pedir 'POST' '/api/negocios/999999/datos-gratis'
    Comprobar 'Datos gratis en negocio inexistente da 404' ($inexistente.Codigo -eq 404) "Codigo: $($inexistente.Codigo)"

    # Edicion manual de correo (respaldo cuando no hay proveedor)
    $patch = Pedir 'PATCH' "/api/negocios/$id" (@{ correo = "manual-$sufijo@ejemplo.test" } | ConvertTo-Json)
    Comprobar 'El correo manual se guarda en la ficha' ($patch.Codigo -eq 200 -and $patch.Cuerpo.correo -eq "manual-$sufijo@ejemplo.test")

    $borrar = Pedir 'DELETE' "/api/negocios/$id"
    Comprobar 'Borrar el negocio temporal devuelve 204' ($borrar.Codigo -eq 204)
    if ($borrar.Codigo -eq 204) {
        $creados = @($creados | Where-Object { $_ -ne $id })
    }
} catch {
    Comprobar 'La prueba termino sin errores inesperados' $false $_.Exception.Message
} finally {
    foreach ($idPendiente in $creados) {
        $borrarPendiente = Pedir 'DELETE' "/api/negocios/$idPendiente"
        if ($borrarPendiente.Codigo -ne 204) {
            Write-Host ("  [AVISO] No se pudo borrar el negocio temporal " + $idPendiente) -ForegroundColor DarkYellow
        }
    }
}

Write-Host ""
if ($fallos -eq 0) {
    $texto = "  RESULTADO: " + $total + "/" + $total + " pruebas correctas."
    if ($omitidas -gt 0) { $texto += "  ($omitidas omitida por cuota)" }
    Write-Host $texto -ForegroundColor Green
    Write-Host ""
    exit 0
} else {
    Write-Host ("  RESULTADO: " + $fallos + " de " + $total + " pruebas fallaron.") -ForegroundColor Red
    Write-Host ""
    exit 1
}
