# =========================================================
#  PRUEBA AUTOMATICA - ETAPA 6 (generador de paginas web)
#  Requiere el backend arrancado.
#  Ejecutar:  .\pruebas\prueba-etapa6.ps1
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
        $tipo = [string]$r.Headers['Content-Type']
        if ($r.Content -and $tipo -match 'application/json') {
            $obj = $r.Content | ConvertFrom-Json
        }
        [pscustomobject]@{
            Codigo     = [int]$r.StatusCode
            Cuerpo     = $obj
            Texto      = $r.Content
            Encabezados = $r.Headers
        }
    } catch {
        $resp = $_.Exception.Response
        $codigo = 0
        if ($resp) { $codigo = [int]$resp.StatusCode }
        $obj = $null
        if ($_.ErrorDetails.Message) {
            try { $obj = $_.ErrorDetails.Message | ConvertFrom-Json } catch { }
        }
        [pscustomobject]@{
            Codigo     = $codigo
            Cuerpo     = $obj
            Texto      = ''
            Encabezados = @{}
        }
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

function Nuevo-Negocio {
    param([string]$Nombre, [string]$Categoria, [string]$Sufijo)
    $cuerpo = @{
        nombre    = $Nombre
        categoria = $Categoria
        direccion = "Calle de Prueba $Sufijo"
        ciudad    = 'Montevideo'
        barrio    = 'Centro'
        telefono  = "+598 99 " + (Get-Random -Minimum 100000 -Maximum 999999)
        horarios  = 'Lun a Vie 09:00-18:00'
        fuente    = 'manual'
        notas     = 'Negocio temporal creado por la prueba de la etapa 6'
    } | ConvertTo-Json
    Pedir 'POST' '/api/negocios' $cuerpo
}

Write-Host ""
Write-Host "  PRUEBA ETAPA 6 - Generador de paginas web" -ForegroundColor Cyan
Write-Host "  ========================================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

$inicial = Pedir 'GET' '/api/paginas/estado'
Comprobar 'El resumen de paginas responde' ($inicial.Codigo -eq 200) "Codigo: $($inicial.Codigo)"
Comprobar 'El resumen trae un total numerico' ($null -ne $inicial.Cuerpo.total) "total=$($inicial.Cuerpo.total)"
$paginasIniciales = [int]$inicial.Cuerpo.total

$sufijo = Get-Date -Format 'HHmmssfff'
$nombre = "Prueba Demo $sufijo"

try {
    # --- 1. Crear un negocio temporal ---
    $alta = Nuevo-Negocio -Nombre $nombre -Categoria 'Barbería' -Sufijo $sufijo
    Comprobar 'Crear negocio temporal devuelve 201' ($alta.Codigo -eq 201) "Codigo: $($alta.Codigo)"
    if ($alta.Codigo -ne 201) { throw 'No se pudo crear el negocio temporal' }
    $id = $alta.Cuerpo.id
    $creados += $id

    # --- 2. Generar la primera pagina ---
    $generar = Pedir 'POST' "/api/negocios/$id/pagina"
    Comprobar 'Generar la pagina devuelve 201' ($generar.Codigo -eq 201) "Codigo: $($generar.Codigo)"
    if ($generar.Codigo -ne 201) { throw 'No se pudo generar la pagina' }
    $pagina = $generar.Cuerpo
    $paginaId = $pagina.id

    Comprobar 'La pagina trae id' ($paginaId -gt 0) "id=$paginaId"
    Comprobar 'La pagina pertenece al negocio' ($pagina.negocio_id -eq $id) "negocio_id=$($pagina.negocio_id)"
    Comprobar 'El titulo incluye el nombre' ($pagina.titulo.Contains($nombre)) "titulo=$($pagina.titulo)"
    Comprobar 'El slug no esta vacio' (-not [string]::IsNullOrWhiteSpace($pagina.slug)) "slug=$($pagina.slug)"
    Comprobar 'El rubro detectado es barberia' ($pagina.rubro -eq 'barberia') "rubro=$($pagina.rubro)"
    Comprobar 'Sin informe de IA, usa_analisis es falso' ($pagina.usa_analisis -eq $false) "usa_analisis=$($pagina.usa_analisis)"
    Comprobar 'Trae URL de vista' ($pagina.url_vista -eq "/api/paginas/$paginaId/vista") "url=$($pagina.url_vista)"
    Comprobar 'Trae URL de descarga' ($pagina.url_descarga -eq "/api/paginas/$paginaId/descargar") "url=$($pagina.url_descarga)"

    # --- 3. Vista previa real ---
    $vista = Pedir 'GET' $pagina.url_vista
    Comprobar 'La vista previa responde 200' ($vista.Codigo -eq 200) "Codigo: $($vista.Codigo)"
    Comprobar 'La vista previa es HTML' ([string]$vista.Encabezados['Content-Type'] -match 'text/html') "Content-Type: $($vista.Encabezados['Content-Type'])"
    Comprobar 'Empieza con doctype' ($vista.Texto.StartsWith('<!doctype html>')) "inicio=$($vista.Texto.Substring(0, [Math]::Min(30, $vista.Texto.Length)))"
    Comprobar 'Tiene meta viewport' ($vista.Texto.Contains('name="viewport"'))
    Comprobar 'No contiene etiquetas script' (-not $vista.Texto.Contains('<script'))
    Comprobar 'Contiene el nombre del negocio' ($vista.Texto.Contains($nombre))
    Comprobar 'Contiene el telefono del negocio' ($vista.Texto.Contains($alta.Cuerpo.telefono))
    Comprobar 'Contiene un enlace de WhatsApp' ($vista.Texto.Contains('wa.me/598'))
    Comprobar 'Contiene los horarios' ($vista.Texto.Contains('Lun a Vie 09:00-18:00'))
    Comprobar 'Muestra el aviso de vista previa' ($vista.Texto.Contains('Vista previa'))
    Comprobar 'El HTML tiene un tamano razonable' ($vista.Texto.Length -gt 5000 -and $vista.Texto.Length -lt 60000) "bytes=$($vista.Texto.Length)"

    # --- 4. Descarga ---
    $descarga = Pedir 'GET' $pagina.url_descarga
    Comprobar 'La descarga responde 200' ($descarga.Codigo -eq 200) "Codigo: $($descarga.Codigo)"
    Comprobar 'La descarga pide guardar el archivo' ([string]$descarga.Encabezados['Content-Disposition'] -match 'attachment') "Content-Disposition: $($descarga.Encabezados['Content-Disposition'])"
    Comprobar 'El archivo descargado es igual a la vista' ($descarga.Texto -eq $vista.Texto) "vista=$($vista.Texto.Length) descarga=$($descarga.Texto.Length)"

    # --- 5. Historial y negocio actualizado ---
    $historial = Pedir 'GET' "/api/negocios/$id/paginas"
    Comprobar 'El historial devuelve 200' ($historial.Codigo -eq 200) "Codigo: $($historial.Codigo)"
    Comprobar 'Hay una version guardada' (@($historial.Cuerpo).Count -eq 1) "cantidad=$(@($historial.Cuerpo).Count)"

    $detalle = Pedir 'GET' "/api/negocios/$id"
    Comprobar 'El negocio trae pagina_id' ($detalle.Cuerpo.pagina_id -eq $paginaId) "pagina_id=$($detalle.Cuerpo.pagina_id)"
    Comprobar 'El negocio trae la fecha de la pagina' ($null -ne $detalle.Cuerpo.fecha_pagina) "fecha=$($detalle.Cuerpo.fecha_pagina)"

    # --- 6. Regenerar conserva la version anterior ---
    $generar2 = Pedir 'POST' "/api/negocios/$id/pagina"
    Comprobar 'Volver a generar devuelve 201' ($generar2.Codigo -eq 201) "Codigo: $($generar2.Codigo)"
    Comprobar 'La version nueva tiene otro id' ($generar2.Cuerpo.id -ne $paginaId) "antes=$paginaId despues=$($generar2.Cuerpo.id)"

    $historial2 = Pedir 'GET' "/api/negocios/$id/paginas"
    Comprobar 'El historial ahora tiene dos versiones' (@($historial2.Cuerpo).Count -eq 2) "cantidad=$(@($historial2.Cuerpo).Count)"
    Comprobar 'El historial muestra primero la ultima' ($historial2.Cuerpo[0].id -eq $generar2.Cuerpo.id) "primero=$($historial2.Cuerpo[0].id) ultima=$($generar2.Cuerpo.id)"

    $detalle2 = Pedir 'GET' "/api/negocios/$id"
    Comprobar 'El negocio apunta a la ultima version' ($detalle2.Cuerpo.pagina_id -eq $generar2.Cuerpo.id) "pagina_id=$($detalle2.Cuerpo.pagina_id)"

    $vistaVieja = Pedir 'GET' $pagina.url_vista
    Comprobar 'La version anterior sigue disponible' ($vistaVieja.Codigo -eq 200) "Codigo: $($vistaVieja.Codigo)"

    # --- 7. Con informe de IA (opcional si Gemini responde) ---
    Write-Host "          (probando el uso del informe de IA; puede tardar unos segundos...)" -ForegroundColor DarkGray
    $informe = Pedir 'POST' "/api/negocios/$id/analisis"
    if ($informe.Codigo -eq 201) {
        $generarIa = Pedir 'POST' "/api/negocios/$id/pagina"
        Comprobar 'Con informe de IA, la pagina se genera' ($generarIa.Codigo -eq 201) "Codigo: $($generarIa.Codigo)"
        Comprobar 'La pagina marca usa_analisis' ($generarIa.Cuerpo.usa_analisis -eq $true) "usa_analisis=$($generarIa.Cuerpo.usa_analisis)"
        $vistaIa = Pedir 'GET' $generarIa.Cuerpo.url_vista
        Comprobar 'La vista previa menciona el informe de IA' ($vistaIa.Texto.Contains('Informe IA')) "Codigo: $($vistaIa.Codigo)"
    } else {
        $script:omitidas++
        Write-Host "  [OMITE] Uso del informe de IA: servicio externo no disponible" -ForegroundColor DarkYellow
        if ($informe.Cuerpo.detail.mensaje) {
            Write-Host ("          mensaje: " + $informe.Cuerpo.detail.mensaje) -ForegroundColor DarkGray
        }
    }

    # --- 8. Escapado de datos peligrosos ---
    $xss = Nuevo-Negocio -Nombre "<script>alert('xss')</script> $sufijo" -Categoria 'Restaurante' -Sufijo "xss-$sufijo"
    Comprobar 'Crear negocio con nombre peligroso devuelve 201' ($xss.Codigo -eq 201) "Codigo: $($xss.Codigo)"
    if ($xss.Codigo -eq 201) {
        $creados += $xss.Cuerpo.id
        $paginaXss = Pedir 'POST' "/api/negocios/$($xss.Cuerpo.id)/pagina"
        Comprobar 'Generar la pagina del negocio peligroso devuelve 201' ($paginaXss.Codigo -eq 201) "Codigo: $($paginaXss.Codigo)"
        if ($paginaXss.Codigo -eq 201) {
            $vistaXss = Pedir 'GET' $paginaXss.Cuerpo.url_vista
            Comprobar 'El HTML no ejecuta el script inyectado' (-not $vistaXss.Texto.Contains('<script'))
            Comprobar 'El HTML muestra el texto escapado' ($vistaXss.Texto.Contains('&lt;script&gt;'))

            $borrarXss = Pedir 'DELETE' "/api/negocios/$($xss.Cuerpo.id)"
            Comprobar 'Borrar el negocio peligroso devuelve 204' ($borrarXss.Codigo -eq 204) "Codigo: $($borrarXss.Codigo)"
            if ($borrarXss.Codigo -eq 204) {
                $creados = @($creados | Where-Object { $_ -ne $xss.Cuerpo.id })
                $vistaBorrada = Pedir 'GET' $paginaXss.Cuerpo.url_vista
                Comprobar 'Al borrar el negocio desaparece su pagina' ($vistaBorrada.Codigo -eq 404) "Codigo: $($vistaBorrada.Codigo)"
            }
        }
    }

    # --- 9. Errores claros ---
    $negocioInexistente = Pedir 'POST' '/api/negocios/999999/pagina'
    Comprobar 'Generar para un negocio inexistente da 404' ($negocioInexistente.Codigo -eq 404) "Codigo: $($negocioInexistente.Codigo)"
    $historialInexistente = Pedir 'GET' '/api/negocios/999999/paginas'
    Comprobar 'El historial de un negocio inexistente da 404' ($historialInexistente.Codigo -eq 404) "Codigo: $($historialInexistente.Codigo)"
    $vistaInexistente = Pedir 'GET' '/api/paginas/999999/vista'
    Comprobar 'La vista de una pagina inexistente da 404' ($vistaInexistente.Codigo -eq 404) "Codigo: $($vistaInexistente.Codigo)"
    $descargaInexistente = Pedir 'GET' '/api/paginas/999999/descargar'
    Comprobar 'La descarga de una pagina inexistente da 404' ($descargaInexistente.Codigo -eq 404) "Codigo: $($descargaInexistente.Codigo)"

    # --- 10. Borrado en cascada del negocio principal ---
    $borrar = Pedir 'DELETE' "/api/negocios/$id"
    Comprobar 'Borrar el negocio principal devuelve 204' ($borrar.Codigo -eq 204) "Codigo: $($borrar.Codigo)"
    if ($borrar.Codigo -eq 204) {
        $creados = @($creados | Where-Object { $_ -ne $id })
        $historialBorrado = Pedir 'GET' "/api/negocios/$id/paginas"
        Comprobar 'Al borrar el negocio, su historial da 404' ($historialBorrado.Codigo -eq 404) "Codigo: $($historialBorrado.Codigo)"
        $vistaBorrada = Pedir 'GET' $pagina.url_vista
        Comprobar 'Al borrar el negocio, su pagina da 404' ($vistaBorrada.Codigo -eq 404) "Codigo: $($vistaBorrada.Codigo)"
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

$final = Pedir 'GET' '/api/paginas/estado'
Comprobar 'El total de paginas vuelve al inicio' ($final.Cuerpo.total -eq $paginasIniciales) "inicio=$paginasIniciales final=$($final.Cuerpo.total)"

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
