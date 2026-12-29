# =========================================================
#  PRUEBA AUTOMATICA - FICHAS DE CLIENTES Y COMUNICACIONES
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  Ejecutar:  .\pruebas\prueba-clientes-comunicaciones.ps1
# =========================================================

$base = 'http://127.0.0.1:8000'
$fallos = 0
$total = 0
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
        [pscustomobject]@{ Codigo = [int]$r.StatusCode; Cuerpo = $obj; Texto = $r.Content }
    } catch {
        $resp = $_.Exception.Response
        $codigo = 0
        if ($resp) { $codigo = [int]$resp.StatusCode }
        $obj = $null
        if ($_.ErrorDetails.Message) {
            try { $obj = $_.ErrorDetails.Message | ConvertFrom-Json } catch { }
        }
        [pscustomobject]@{ Codigo = $codigo; Cuerpo = $obj; Texto = '' }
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
Write-Host "  PRUEBA CLIENTES - Fichas, WhatsApp e historial" -ForegroundColor Cyan
Write-Host "  ==============================================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

$resumenInicial = Pedir 'GET' '/api/dashboard/resumen'
Comprobar 'El resumen del panel responde 200' ($resumenInicial.Codigo -eq 200) "Codigo: $($resumenInicial.Codigo)"
Comprobar 'El resumen trae negocios_con_web' ($null -ne $resumenInicial.Cuerpo.negocios_con_web)
Comprobar 'El resumen trae negocios_con_telefono' ($null -ne $resumenInicial.Cuerpo.negocios_con_telefono)
Comprobar 'El resumen trae prospectos_por_estado' ($null -ne $resumenInicial.Cuerpo.prospectos_por_estado)
Comprobar 'El resumen trae comunicaciones_total' ($null -ne $resumenInicial.Cuerpo.comunicaciones_total)
Comprobar 'El resumen trae ultimos_contactos' ($null -ne $resumenInicial.Cuerpo.ultimos_contactos)
$comunicacionesIniciales = [int]$resumenInicial.Cuerpo.comunicaciones_total

$config = Pedir 'GET' '/api/prospectos/estados'
Comprobar 'Estados incluye canales de comunicacion' (@($config.Cuerpo.canales).Count -ge 4)
Comprobar 'Canales incluye whatsapp' (@($config.Cuerpo.canales) -contains 'whatsapp')
Comprobar 'Estados incluye resultados de comunicacion' (@($config.Cuerpo.resultados).Count -ge 4)
Comprobar 'Resultados incluye sin_respuesta' (@($config.Cuerpo.resultados) -contains 'sin_respuesta')
Comprobar 'Etiquetas de canal en espanol' ($config.Cuerpo.etiquetas_canal.whatsapp -eq 'WhatsApp')
Comprobar 'Etiquetas de resultado en espanol' ($config.Cuerpo.etiquetas_resultado.interesado -eq 'Interesado')

$sufijo = Get-Date -Format 'HHmmssfff'
$nombre = "Prueba Cliente $sufijo"

try {
    # --- 1. Crear negocio temporal con datos completos ---
    $telefono = "+598 99 " + (Get-Random -Minimum 100000 -Maximum 999999)
    $cuerpo = @{
        nombre    = $nombre
        categoria = 'Restaurante'
        direccion = "Calle de Prueba $sufijo"
        ciudad    = 'Montevideo'
        barrio    = 'Pocitos'
        telefono  = $telefono
        correo    = "prueba-$sufijo@ejemplo.test"
        sitio_web = 'https://ejemplo.test'
        latitud   = -34.905
        longitud  = -56.155
        horarios  = 'Lun a Vie 09:00-18:00'
        fuente    = 'manual'
        notas     = 'Negocio temporal de la prueba de clientes'
    } | ConvertTo-Json

    $alta = Pedir 'POST' '/api/negocios' $cuerpo
    Comprobar 'Crear negocio temporal devuelve 201' ($alta.Codigo -eq 201) "Codigo: $($alta.Codigo)"
    if ($alta.Codigo -ne 201) { throw 'No se pudo crear el negocio temporal' }
    $id = $alta.Cuerpo.id
    $creados += $id

    $whatsapp = [string]$alta.Cuerpo.whatsapp
    Comprobar 'El negocio devuelve numero de WhatsApp internacional' ($whatsapp.StartsWith('598') -and $whatsapp.Length -eq 11) "whatsapp=$whatsapp"

    $listaProspectos = Pedir 'GET' '/api/prospectos'
    $prospecto = @($listaProspectos.Cuerpo | Where-Object { $_.negocio_id -eq $id }) | Select-Object -First 1
    Comprobar 'El negocio crea su prospecto automaticamente' ($null -ne $prospecto -and $prospecto.estado -eq 'nuevo')
    if ($null -eq $prospecto) { throw 'No se creo el prospecto temporal' }
    $prospectoId = $prospecto.id

    $historialVacio = Pedir 'GET' "/api/prospectos/$prospectoId/comunicaciones"
    Comprobar 'El historial arranca vacio' ($historialVacio.Codigo -eq 200 -and @($historialVacio.Cuerpo).Count -eq 0)

    # --- 2. Registrar contacto por WhatsApp y actualizar estado ---
    $contacto1 = @{
        canal        = 'whatsapp'
        resultado    = 'interesado'
        nota         = 'Primer mensaje enviado. Quedo en responder.'
        estado_nuevo = 'contactado'
    } | ConvertTo-Json
    $crear1 = Pedir 'POST' "/api/prospectos/$prospectoId/comunicaciones" $contacto1
    Comprobar 'Registrar contacto devuelve 201' ($crear1.Codigo -eq 201) "Codigo: $($crear1.Codigo)"
    Comprobar 'El contacto guarda canal, resultado y nota' (
        $crear1.Cuerpo.canal -eq 'whatsapp' -and
        $crear1.Cuerpo.resultado -eq 'interesado' -and
        $crear1.Cuerpo.nota -eq 'Primer mensaje enviado. Quedo en responder.'
    )
    Comprobar 'El contacto pertenece al prospecto' ($crear1.Cuerpo.prospecto_id -eq $prospectoId)

    $detalleProspecto = Pedir 'GET' "/api/prospectos/$prospectoId"
    Comprobar 'El estado del proceso paso a contactado' ($detalleProspecto.Cuerpo.estado -eq 'contactado') "estado=$($detalleProspecto.Cuerpo.estado)"

    # --- 3. Segundo contacto con fecha y sin cambiar estado ---
    $contacto2 = @{
        canal     = 'llamada'
        resultado = 'sin_respuesta'
        nota      = 'Llamada sin respuesta.'
        fecha     = '2026-12-01T15:30:00.000Z'
    } | ConvertTo-Json
    $crear2 = Pedir 'POST' "/api/prospectos/$prospectoId/comunicaciones" $contacto2
    Comprobar 'Registrar segundo contacto devuelve 201' ($crear2.Codigo -eq 201) "Codigo: $($crear2.Codigo)"
    $detalleProspecto2 = Pedir 'GET' "/api/prospectos/$prospectoId"
    Comprobar 'Sin estado_nuevo el estado no cambia' ($detalleProspecto2.Cuerpo.estado -eq 'contactado') "estado=$($detalleProspecto2.Cuerpo.estado)"

    $historial = Pedir 'GET' "/api/prospectos/$prospectoId/comunicaciones"
    Comprobar 'El historial lista los 2 contactos' (@($historial.Cuerpo).Count -eq 2) "cantidad=$(@($historial.Cuerpo).Count)"
    Comprobar 'El historial viene del mas nuevo al mas viejo' ($historial.Cuerpo[0].id -eq $crear1.Cuerpo.id) "primero=$($historial.Cuerpo[0].id)"

    # --- 4. Dashboard refleja el contacto ---
    $resumen = Pedir 'GET' '/api/dashboard/resumen'
    Comprobar 'El total de comunicaciones subio en 2' ($resumen.Cuerpo.comunicaciones_total -eq ($comunicacionesIniciales + 2)) "total=$($resumen.Cuerpo.comunicaciones_total)"
    $nombresRecientes = @($resumen.Cuerpo.ultimos_contactos | ForEach-Object { $_.nombre_negocio })
    Comprobar 'El ultimo contacto aparece en el panel' ($nombresRecientes -contains $nombre) "nombres=$($nombresRecientes -join ', ')"
    Comprobar 'El contador de contactados subio' ([int]$resumen.Cuerpo.prospectos_por_estado.contactado -ge 1)

    # --- 5. Validaciones ---
    $canalInvalido = Pedir 'POST' "/api/prospectos/$prospectoId/comunicaciones" (@{ canal = 'paloma'; resultado = 'otro'; nota = '' } | ConvertTo-Json)
    Comprobar 'Un canal invalido da 422' ($canalInvalido.Codigo -eq 422) "Codigo: $($canalInvalido.Codigo)"

    $estadoInvalido = Pedir 'POST' "/api/prospectos/$prospectoId/comunicaciones" (@{ canal = 'whatsapp'; resultado = 'otro'; nota = ''; estado_nuevo = 'inventado' } | ConvertTo-Json)
    Comprobar 'Un estado_nuevo invalido da 422' ($estadoInvalido.Codigo -eq 422) "Codigo: $($estadoInvalido.Codigo)"

    $prospectoInexistente = Pedir 'POST' '/api/prospectos/999999/comunicaciones' (@{ canal = 'whatsapp'; resultado = 'otro'; nota = '' } | ConvertTo-Json)
    Comprobar 'Registrar contacto en prospecto inexistente da 404' ($prospectoInexistente.Codigo -eq 404) "Codigo: $($prospectoInexistente.Codigo)"

    $historialInexistente = Pedir 'GET' '/api/prospectos/999999/comunicaciones'
    Comprobar 'Historial de prospecto inexistente da 404' ($historialInexistente.Codigo -eq 404) "Codigo: $($historialInexistente.Codigo)"

    # --- 6. Eliminar un contacto ---
    $borrarContacto = Pedir 'DELETE' "/api/comunicaciones/$($crear2.Cuerpo.id)"
    Comprobar 'Eliminar un contacto devuelve 204' ($borrarContacto.Codigo -eq 204) "Codigo: $($borrarContacto.Codigo)"
    $historial3 = Pedir 'GET' "/api/prospectos/$prospectoId/comunicaciones"
    Comprobar 'Queda 1 contacto en el historial' (@($historial3.Cuerpo).Count -eq 1) "cantidad=$(@($historial3.Cuerpo).Count)"
    $borrarInexistente = Pedir 'DELETE' '/api/comunicaciones/999999'
    Comprobar 'Eliminar contacto inexistente da 404' ($borrarInexistente.Codigo -eq 404) "Codigo: $($borrarInexistente.Codigo)"

    # --- 7. Borrar negocio limpia todo en cascada ---
    $borrar = Pedir 'DELETE' "/api/negocios/$id"
    Comprobar 'Borrar el negocio temporal devuelve 204' ($borrar.Codigo -eq 204) "Codigo: $($borrar.Codigo)"
    if ($borrar.Codigo -eq 204) {
        $creados = @($creados | Where-Object { $_ -ne $id })
        $historialBorrado = Pedir 'GET' "/api/prospectos/$prospectoId/comunicaciones"
        Comprobar 'Al borrar el negocio desaparece su historial' ($historialBorrado.Codigo -eq 404) "Codigo: $($historialBorrado.Codigo)"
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

$resumenFinal = Pedir 'GET' '/api/dashboard/resumen'
Comprobar 'El total de comunicaciones vuelve al inicio' ($resumenFinal.Cuerpo.comunicaciones_total -eq $comunicacionesIniciales) "inicio=$comunicacionesIniciales final=$($resumenFinal.Cuerpo.comunicaciones_total)"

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
