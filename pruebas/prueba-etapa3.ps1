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
Comprobar 'Los 5 negocios de ejemplo estan en la base' ($seed1.Codigo -eq 200 -and $sumaSeed -eq 5) "creados=$($seed1.Cuerpo.creados) existian=$($seed1.Cuerpo.ya_existian)"

# --- 3. Idempotencia: cargar dos veces no duplica ---
$seed2 = Pedir 'POST' '/api/negocios/datos-ejemplo'
Comprobar 'Cargar los ejemplos otra vez NO duplica' ($seed2.Cuerpo.creados -eq 0 -and $seed2.Cuerpo.ya_existian -eq 5) "creados=$($seed2.Cuerpo.creados) existian=$($seed2.Cuerpo.ya_existian)"

# --- 4. Listado y filtros (sin depender de una base vacia) ---
$saludAhora = Pedir 'GET' '/api/salud'
$todos = Pedir 'GET' '/api/negocios?limite=500'
$cantidadTodos = @($todos.Cuerpo).Count
Comprobar 'GET /api/negocios devuelve los negocios guardados' ($todos.Codigo -eq 200 -and $cantidadTodos -ge 5 -and $cantidadTodos -eq $saludAhora.Cuerpo.negocios) "cantidad=$cantidadTodos salud=$($saludAhora.Cuerpo.negocios)"

$sinWeb = Pedir 'GET' '/api/negocios?sin_web=true&limite=500'
$esperadoSinWeb = @($todos.Cuerpo | Where-Object { -not $_.sitio_web }).Count
$cantidadSinWeb = @($sinWeb.Cuerpo).Count
$sinWebConWeb = @($sinWeb.Cuerpo | Where-Object { $_.sitio_web }).Count
Comprobar 'El filtro "sin_web" coincide con el listado' ($sinWeb.Codigo -eq 200 -and $cantidadSinWeb -eq $esperadoSinWeb -and $sinWebConWeb -eq 0) "filtro=$cantidadSinWeb esperado=$esperadoSinWeb con_web=$sinWebConWeb"

$busqueda = Pedir 'GET' '/api/negocios?q=barberia&limite=500'
Comprobar 'La busqueda "barberia" encuentra el negocio' ($busqueda.Codigo -eq 200 -and @($busqueda.Cuerpo).Count -ge 1) "cantidad=$(@($busqueda.Cuerpo).Count)"

$busqueda2 = Pedir 'GET' '/api/negocios?q=barberia+el+corte&limite=500'
$conCorte = @($busqueda2.Cuerpo | Where-Object { $_.nombre -like '*Corte*' }).Count
Comprobar 'Busqueda de varias palabras y sin tildes' ($busqueda2.Codigo -eq 200 -and $conCorte -ge 1 -and $conCorte -eq @($busqueda2.Cuerpo).Count) "cantidad=$(@($busqueda2.Cuerpo).Count) con_corte=$conCorte"

# --- 5. Crear un negocio nuevo (datos unicos por ejecucion) ---
$marca = Get-Date -Format 'yyyyMMddHHmmss'
$datosPrueba = @{
    nombre    = "Prueba Duplicados $marca"
    categoria = 'Test'
    direccion = 'Calle Falsa 123'
    ciudad    = 'Montevideo'
    telefono  = '+598 99 555-' + $marca.Substring($marca.Length - 4)
    sitio_web = ''
}
$nuevo = Pedir 'POST' '/api/negocios' ($datosPrueba | ConvertTo-Json -Compress)
Comprobar 'Se crea un negocio nuevo (201)' ($nuevo.Codigo -eq 201) "Codigo: $($nuevo.Codigo)"
$idPrueba = $nuevo.Cuerpo.id

# --- 6. Duplicados ---
$dup1 = Pedir 'POST' '/api/negocios' ($datosPrueba | ConvertTo-Json -Compress)
Comprobar 'Duplicado exacto rechazado (409)' ($dup1.Codigo -eq 409) "Codigo: $($dup1.Codigo)"

$datosDup2 = @{
    nombre    = '  ' + $datosPrueba.nombre.ToUpper() + ' '
    categoria = 'Test'
    direccion = 'calle falsa 123'
    ciudad    = 'Montevideo'
    telefono  = ''
    sitio_web = ''
}
$dup2 = Pedir 'POST' '/api/negocios' ($datosDup2 | ConvertTo-Json -Compress)
Comprobar 'Duplicado con mayusculas/espacios rechazado (409)' ($dup2.Codigo -eq 409) "Codigo: $($dup2.Codigo)"

$datosDup3 = @{
    nombre    = 'Otro Nombre Distinto ' + $marca
    categoria = 'Test'
    direccion = 'Otra Calle 999'
    ciudad    = 'Montevideo'
    telefono  = $datosPrueba.telefono
    sitio_web = ''
}
$dup3 = Pedir 'POST' '/api/negocios' ($datosDup3 | ConvertTo-Json -Compress)
Comprobar 'Mismo telefono con otro nombre rechazado (409)' ($dup3.Codigo -eq 409) "Codigo: $($dup3.Codigo)"

# --- 7. Prospecto automatico + cambio de estado ---
$prospectos = Pedir 'GET' '/api/prospectos'
$totalProspectos = @($prospectos.Cuerpo).Count
$esperadoProspectos = [int]$saludAhora.Cuerpo.prospectos + 1
Comprobar 'Cada negocio tiene su prospecto' ($prospectos.Codigo -eq 200 -and $totalProspectos -eq $esperadoProspectos) "prospectos=$totalProspectos esperado=$esperadoProspectos"

$conNegocio = @($prospectos.Cuerpo | Where-Object { $_.negocio -ne $null }).Count
Comprobar 'Los prospectos traen los datos del negocio' ($conNegocio -eq $totalProspectos) "con_negocio=$conNegocio total=$totalProspectos"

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

# --- 10. Limpiar los ejemplos de prueba para no dejar datos ficticios ---
$todosFinal = Pedir 'GET' '/api/negocios?limite=500'
$ejemplos = @($todosFinal.Cuerpo | Where-Object { $_.fuente -in @('ejemplo', 'simulacion') })
foreach ($ejemplo in $ejemplos) {
    Pedir 'DELETE' ("/api/negocios/" + $ejemplo.id) | Out-Null
}
$quedanEjemplos = @((Pedir 'GET' '/api/negocios?limite=500').Cuerpo | Where-Object { $_.fuente -in @('ejemplo', 'simulacion') }).Count
Comprobar 'Los ejemplos de prueba se limpian de la base' ($quedanEjemplos -eq 0) "quedan=$quedanEjemplos"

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
