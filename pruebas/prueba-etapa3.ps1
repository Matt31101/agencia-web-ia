# =========================================================
#  PRUEBA AUTOMATICA - ETAPA 3 (base de datos y endpoints)
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  Ejecutar:  .\pruebas\prueba-etapa3.ps1
# =========================================================

$base = 'http://127.0.0.1:8000'
$fallos = 0
$total = 0

function Pedir {
    param($Metodo, $Ruta, $Cuerpo)
    $params = @{
        Uri                = "$base$Ruta"
        Method             = $Metodo
        TimeoutSec         = 10
        UseBasicParsing    = $true
    }
    if ($Cuerpo) {
        $params.Body = $Cuerpo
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
    param([string]$Descripcion, [bool]$Condicion, [string]$Detalle)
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
Write-Host "  PRUEBA ETAPA 3 - Base de datos y endpoints" -ForegroundColor Cyan
Write-Host "  ==========================================" -ForegroundColor Cyan
Write-Host ""

# --- 0. Esperar a que el servidor responda ---
$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo 'Arranca uvicorn antes de ejecutar la prueba.'
if (-not $listo) { exit 1 }

# --- 1. Estado inicial ---
$salud = Pedir 'GET' '/api/salud'
Comprobar 'La base de datos responde (/api/salud)' ($salud.Codigo -eq 200) "Codigo: $($salud.Codigo)"
Write-Host ("          negocios=" + $salud.Cuerpo.negocios + "  prospectos=" + $salud.Cuerpo.prospectos) -ForegroundColor DarkGray

# --- 2. Cargar datos de ejemplo ---
$seed1 = Pedir 'POST' '/api/negocios/datos-ejemplo'
$sumaSeed = [int]$seed1.Cuerpo.creados + [int]$seed1.Cuerpo.ya_existian
Comprobar 'Los 5 negocios de ejemplo estan en la base' ($seed1.Codigo -eq 200 -and $sumaSeed -eq 5 -and $seed1.Cuerpo.total_negocios -eq 5) "creados=$($seed1.Cuerpo.creados) existian=$($seed1.Cuerpo.ya_existian)"

# --- 3. Idempotencia: cargar dos veces no duplica ---
$seed2 = Pedir 'POST' '/api/negocios/datos-ejemplo'
Comprobar 'Cargar los ejemplos otra vez NO duplica' ($seed2.Cuerpo.creados -eq 0 -and $seed2.Cuerpo.ya_existian -eq 5) "creados=$($seed2.Cuerpo.creados) existian=$($seed2.Cuerpo.ya_existian)"

# --- 4. Listado y filtros ---
$todos = Pedir 'GET' '/api/negocios'
Comprobar 'GET /api/negocios devuelve los 5 negocios' ($todos.Codigo -eq 200 -and @($todos.Cuerpo).Count -eq 5) "cantidad=$(@($todos.Cuerpo).Count)"

$sinWeb = Pedir 'GET' '/api/negocios?sin_web=true'
Comprobar 'Filtro "sin_web" devuelve 3 negocios' (@($sinWeb.Cuerpo).Count -eq 3) "cantidad=$(@($sinWeb.Cuerpo).Count)"

$busqueda = Pedir 'GET' '/api/negocios?q=barberia'
Comprobar 'La busqueda "barberia" encuentra el negocio' (@($busqueda.Cuerpo).Count -ge 1) "cantidad=$(@($busqueda.Cuerpo).Count)"

$busqueda2 = Pedir 'GET' '/api/negocios?q=PALERMO+barberia'
Comprobar 'Busqueda de varias palabras y sin tildes' (@($busqueda2.Cuerpo).Count -eq 1) "cantidad=$(@($busqueda2.Cuerpo).Count)"

# --- 5. Crear un negocio nuevo ---
$nuevo = Pedir 'POST' '/api/negocios' '{"nombre":"Prueba Duplicados","categoria":"Test","direccion":"Calle Falsa 123","ciudad":"Buenos Aires","telefono":"+54 11 5555-9999","sitio_web":""}'
Comprobar 'Se crea un negocio nuevo (201)' ($nuevo.Codigo -eq 201) "Codigo: $($nuevo.Codigo)"
$idPrueba = $nuevo.Cuerpo.id

# --- 6. Duplicados ---
$dup1 = Pedir 'POST' '/api/negocios' '{"nombre":"Prueba Duplicados","categoria":"Test","direccion":"Calle Falsa 123","ciudad":"Buenos Aires","telefono":"+54 11 5555-9999","sitio_web":""}'
Comprobar 'Duplicado exacto rechazado (409)' ($dup1.Codigo -eq 409) "Codigo: $($dup1.Codigo)"

$dup2 = Pedir 'POST' '/api/negocios' '{"nombre":"  prueba   DUPLICADOS ","categoria":"Test","direccion":"calle falsa 123","ciudad":"Buenos Aires","telefono":"","sitio_web":""}'
Comprobar 'Duplicado con mayusculas/espacios rechazado (409)' ($dup2.Codigo -eq 409) "Codigo: $($dup2.Codigo)"

$dup3 = Pedir 'POST' '/api/negocios' '{"nombre":"Otro Nombre Distinto","categoria":"Test","direccion":"Otra Calle 999","ciudad":"Buenos Aires","telefono":"011 5555 9999","sitio_web":""}'
Comprobar 'Mismo telefono con otro nombre rechazado (409)' ($dup3.Codigo -eq 409) "Codigo: $($dup3.Codigo)"

# --- 7. Prospecto automatico + cambio de estado ---
$prospectos = Pedir 'GET' '/api/prospectos'
Comprobar 'Cada negocio tiene su prospecto (6)' (@($prospectos.Cuerpo).Count -eq 6) "cantidad=$(@($prospectos.Cuerpo).Count)"

$conNegocio = @($prospectos.Cuerpo | Where-Object { $_.negocio -ne $null }).Count
Comprobar 'Los prospectos traen los datos del negocio' ($conNegocio -eq 6) "con_negocio=$conNegocio"

$miProspecto = @($prospectos.Cuerpo | Where-Object { $_.negocio_id -eq $idPrueba })[0]
$cambio = Pedir 'PATCH' ("/api/prospectos/" + $miProspecto.id) '{"estado":"contactado","precio_propuesto":150000,"notas":"Llamado de prueba"}'
Comprobar 'Se cambia el estado del prospecto a "contactado"' ($cambio.Codigo -eq 200 -and $cambio.Cuerpo.estado -eq 'contactado') "estado=$($cambio.Cuerpo.estado)"

$invalido = Pedir 'PATCH' ("/api/prospectos/" + $miProspecto.id) '{"estado":"estado_que_no_existe"}'
Comprobar 'Un estado invalido es rechazado (422)' ($invalido.Codigo -eq 422) "Codigo: $($invalido.Codigo)"

# --- 8. Editar negocio ---
$editado = Pedir 'PATCH' ("/api/negocios/" + $idPrueba) '{"sitio_web":"https://ejemplo.com","potencial":"alto","estado_analisis":"analizado"}'
Comprobar 'PATCH actualiza la web y el potencial' ($editado.Codigo -eq 200 -and $editado.Cuerpo.potencial -eq 'alto') "potencial=$($editado.Cuerpo.potencial)"

# --- 9. Borrado en cascada ---
$borrado = Pedir 'DELETE' ("/api/negocios/" + $idPrueba)
Comprobar 'Se elimina el negocio (204)' ($borrado.Codigo -eq 204) "Codigo: $($borrado.Codigo)"

$prospectoBorrado = Pedir 'GET' ("/api/prospectos/" + $miProspecto.id)
Comprobar 'Su prospecto se elimino en cascada (404)' ($prospectoBorrado.Codigo -eq 404) "Codigo: $($prospectoBorrado.Codigo)"

$noExiste = Pedir 'GET' '/api/negocios/999999'
Comprobar 'Un negocio inexistente da 404' ($noExiste.Codigo -eq 404) "Codigo: $($noExiste.Codigo)"

# --- Resumen ---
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
