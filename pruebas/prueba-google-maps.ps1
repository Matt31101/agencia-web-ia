# =========================================================
#  PRUEBA AUTOMATICA - FICHA Y DATOS DE GOOGLE MAPS
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  No llama a Google si hay una clave configurada (evita gastos).
#  Ejecutar:  .\pruebas\prueba-google-maps.ps1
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
Write-Host "  PRUEBA GOOGLE MAPS - Campos de ficha y conector" -ForegroundColor Cyan
Write-Host "  ===============================================" -ForegroundColor Cyan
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
Comprobar 'El ping informa si Google Places esta configurado' ($null -ne $ping.Cuerpo.google_places_configurado)
$googleListo = [bool]$ping.Cuerpo.google_places_configurado

$sufijo = Get-Date -Format 'HHmmssfff'
$nombre = "Prueba Google Maps $sufijo"

try {
    $cuerpo = @{
        nombre    = $nombre
        categoria = 'Restaurante'
        direccion = "Calle Maps $sufijo"
        ciudad    = 'Montevideo'
        barrio    = 'Pocitos'
        telefono  = "+598 99 " + (Get-Random -Minimum 100000 -Maximum 999999)
        fuente    = 'manual'
    } | ConvertTo-Json
    $alta = Pedir 'POST' '/api/negocios' $cuerpo
    Comprobar 'Crear negocio temporal devuelve 201' ($alta.Codigo -eq 201) "Codigo: $($alta.Codigo)"
    if ($alta.Codigo -ne 201) { throw 'No se pudo crear el negocio temporal' }
    $id = $alta.Cuerpo.id
    $creados += $id

    # --- 1. La ficha devuelve los campos nuevos vacios ---
    $detalle = Pedir 'GET' "/api/negocios/$id"
    Comprobar 'La ficha trae google_place_id' ($null -ne $detalle.Cuerpo.google_place_id)
    Comprobar 'La ficha trae google_maps_url' ($null -ne $detalle.Cuerpo.google_maps_url)
    Comprobar 'La ficha trae telefono_google' ($null -ne $detalle.Cuerpo.telefono_google)
    Comprobar 'La ficha trae direccion_google' ($null -ne $detalle.Cuerpo.direccion_google)
    Comprobar 'La ficha trae latitud_google y longitud_google' ($null -ne $detalle.Cuerpo.PSObject.Properties['latitud_google'])
    Comprobar 'La ficha trae calificacion_google' ($null -ne $detalle.Cuerpo.PSObject.Properties['calificacion_google'])
    Comprobar 'La ficha trae total_resenas_google' ($detalle.Cuerpo.total_resenas_google -eq 0)
    Comprobar 'La ficha trae resenas_google_detalle como lista' (@($detalle.Cuerpo.resenas_google_detalle).Count -eq 0)
    Comprobar 'La ficha trae horarios_google' ($null -ne $detalle.Cuerpo.horarios_google)
    Comprobar 'La ficha trae foto_google' ($null -ne $detalle.Cuerpo.PSObject.Properties['foto_google'])

    # --- 2. Editar datos del negocio a mano (telefono, correo, direccion, etc.) ---
    $edicion = @{
        telefono  = "+598 99 777777"
        correo    = "cliente-$sufijo@ejemplo.test"
        direccion = "Direccion editada $sufijo"
        sitio_web = 'https://negocio.test'
        horarios  = 'Lun a Vie 10:00-19:00'
        latitud   = -34.905
        longitud  = -56.155
        notas     = 'Notas editadas desde la ficha'
    } | ConvertTo-Json
    $patch = Pedir 'PATCH' "/api/negocios/$id" $edicion
    Comprobar 'Editar datos del negocio devuelve 200' ($patch.Codigo -eq 200) "Codigo: $($patch.Codigo)"
    Comprobar 'Se guarda el correo' ($patch.Cuerpo.correo -eq "cliente-$sufijo@ejemplo.test")
    Comprobar 'Se guarda el telefono' ($patch.Cuerpo.telefono -eq '+598 99 777777')
    Comprobar 'Se guarda la direccion' ($patch.Cuerpo.direccion -eq "Direccion editada $sufijo")
    Comprobar 'Se guarda el sitio web' ($patch.Cuerpo.sitio_web -eq 'https://negocio.test')
    Comprobar 'Se guarda la latitud y longitud' ([double]$patch.Cuerpo.latitud -eq -34.905 -and [double]$patch.Cuerpo.longitud -eq -56.155)
    Comprobar 'El telefono genera WhatsApp internacional' ([string]$patch.Cuerpo.whatsapp -eq '59899777777') "whatsapp=$($patch.Cuerpo.whatsapp)"

    $lista = Pedir 'GET' '/api/prospectos'
    $prospecto = @($lista.Cuerpo | Where-Object { $_.negocio_id -eq $id }) | Select-Object -First 1
    Comprobar 'El prospecto trae los datos nuevos de la ficha' ($null -ne $prospecto -and $prospecto.negocio.correo -eq "cliente-$sufijo@ejemplo.test")

    # --- 3. Conector oficial sin clave: mensaje claro ---
    if (-not $googleListo) {
        $sync = Pedir 'POST' "/api/negocios/$id/google-maps"
        Comprobar 'Sin clave, Actualizar desde Google Maps da 400' ($sync.Codigo -eq 400) "Codigo: $($sync.Codigo)"
        Comprobar 'El error menciona GOOGLE_PLACES_API_KEY' ([string]$sync.Cuerpo.detail -match 'GOOGLE_PLACES_API_KEY') "detalle=$($sync.Cuerpo.detail)"
        $foto = Pedir 'GET' "/api/negocios/$id/google-foto"
        Comprobar 'Sin clave, la foto de Google da 400' ($foto.Codigo -eq 400) "Codigo: $($foto.Codigo)"
    } else {
        Write-Host "  [OMITE] Llamada real a Google Places: hay clave configurada y no se gasta en pruebas" -ForegroundColor DarkYellow
    }

    $inexistente = Pedir 'POST' '/api/negocios/999999/google-maps'
    Comprobar 'Google Maps en negocio inexistente da 404' ($inexistente.Codigo -eq 404) "Codigo: $($inexistente.Codigo)"
    $fotoInexistente = Pedir 'GET' '/api/negocios/999999/google-foto'
    Comprobar 'Foto de Google en negocio inexistente da 404' ($fotoInexistente.Codigo -eq 404) "Codigo: $($fotoInexistente.Codigo)"

    # --- 4. Borrado en cascada ---
    $borrar = Pedir 'DELETE' "/api/negocios/$id"
    Comprobar 'Borrar el negocio temporal devuelve 204' ($borrar.Codigo -eq 204) "Codigo: $($borrar.Codigo)"
    if ($borrar.Codigo -eq 204) {
        $creados = @($creados | Where-Object { $_ -ne $id })
        $borrado = Pedir 'GET' "/api/negocios/$id"
        Comprobar 'El negocio borrado ya no existe' ($borrado.Codigo -eq 404)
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
    Write-Host ("  RESULTADO: " + $total + "/" + $total + " pruebas correctas.") -ForegroundColor Green
    Write-Host ""
    exit 0
} else {
    Write-Host ("  RESULTADO: " + $fallos + " de " + $total + " pruebas fallaron.") -ForegroundColor Red
    Write-Host ""
    exit 1
}
