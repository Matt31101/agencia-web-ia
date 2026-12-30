# =========================================================
#  PRUEBA AUTOMATICA - DATOS EXTRA, AUDITORIA Y ZONA
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  Ejecutar:  .\pruebas\prueba-datos-extra.ps1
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
        [pscustomobject]@{ Codigo = [int]$r.StatusCode; Cuerpo = $obj; Largo = $r.RawContentLength }
    } catch {
        $resp = $_.Exception.Response
        $codigo = 0
        if ($resp) { $codigo = [int]$resp.StatusCode }
        $obj = $null
        if ($_.ErrorDetails.Message) {
            try { $obj = $_.ErrorDetails.Message | ConvertFrom-Json } catch { }
        }
        [pscustomobject]@{ Codigo = $codigo; Cuerpo = $obj; Largo = 0 }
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
Write-Host "  PRUEBA DATOS EXTRA - Campos, auditoria web, zona y filtros" -ForegroundColor Cyan
Write-Host "  ==========================================================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

$sufijo = Get-Date -Format 'HHmmssfff'
$nombre = "Prueba Extra $sufijo"
$nombreSinCoord = "Prueba Sin Coord $sufijo"

try {
    # --- 1. Crear negocio temporal ---
    $alta = Pedir 'POST' '/api/negocios' (@{
        nombre    = $nombre
        categoria = 'Restaurante'
        direccion = "Calle Extra $sufijo"
        ciudad    = 'Montevideo'
        barrio    = 'Centro'
        fuente    = 'manual'
        notas     = 'Negocio temporal de la prueba de datos extra'
    } | ConvertTo-Json)
    Comprobar 'Crear negocio temporal devuelve 201' ($alta.Codigo -eq 201) "Codigo: $($alta.Codigo)"
    if ($alta.Codigo -ne 201) { throw 'No se pudo crear el negocio temporal' }
    $id = $alta.Cuerpo.id
    $creados += $id
    Comprobar 'El negocio nuevo trae los campos extra vacios' (
        $alta.Cuerpo.instagram -eq '' -and $alta.Cuerpo.web_estado -eq '' -and
        $null -ne $alta.Cuerpo.web_auditoria -and $null -ne $alta.Cuerpo.competencia
    )

    # --- 2. Editar campos nuevos ---
    $cambios = @{
        instagram     = "https://instagram.com/prueba$sufijo"
        facebook      = "https://facebook.com/prueba$sufijo"
        redes_extra   = "https://tiktok.com/@prueba$sufijo"
        whatsapp_web  = '+598 99 123 456'
        tipo_cocina   = 'Pizza, parrilla'
        medios_pago   = 'Efectivo, tarjetas'
        accesibilidad = 'Accesible en silla de ruedas'
        servicios     = 'Delivery, para llevar'
        etiquetas     = 'prioridad alta, prueba'
    }
    $editar = Pedir 'PATCH' "/api/negocios/$id" ($cambios | ConvertTo-Json)
    Comprobar 'PATCH con campos nuevos devuelve 200' ($editar.Codigo -eq 200) "Codigo: $($editar.Codigo)"
    Comprobar 'Guarda Instagram y Facebook' (
        $editar.Cuerpo.instagram -eq $cambios.instagram -and
        $editar.Cuerpo.facebook -eq $cambios.facebook
    )
    Comprobar 'Guarda cocina, pagos, accesibilidad, servicios y etiquetas' (
        $editar.Cuerpo.tipo_cocina -eq $cambios.tipo_cocina -and
        $editar.Cuerpo.medios_pago -eq $cambios.medios_pago -and
        $editar.Cuerpo.accesibilidad -eq $cambios.accesibilidad -and
        $editar.Cuerpo.servicios -eq $cambios.servicios -and
        $editar.Cuerpo.etiquetas -eq $cambios.etiquetas
    )
    Comprobar 'WhatsApp web calcula el numero internacional' (
        $editar.Cuerpo.whatsapp -eq '59899123456'
    ) "whatsapp=$($editar.Cuerpo.whatsapp)"

    # --- 3. Busqueda por campos nuevos ---
    $buscar = Pedir 'GET' '/api/negocios?q=prioridad%20alta&incluir_prueba=false&limite=500'
    $encontrado = @($buscar.Cuerpo | Where-Object { $_.id -eq $id }).Count -eq 1
    Comprobar 'La busqueda encuentra por etiquetas propias' $encontrado

    # --- 4. Filtros de datos faltantes ---
    $sinCorreo = Pedir 'GET' '/api/negocios?sin_correo=true&incluir_prueba=false&limite=500'
    Comprobar 'Filtro sin_correo incluye el negocio temporal' (
        @($sinCorreo.Cuerpo | Where-Object { $_.id -eq $id }).Count -eq 1
    )
    $sinRedes = Pedir 'GET' '/api/negocios?sin_redes=true&incluir_prueba=false&limite=500'
    Comprobar 'Filtro sin_redes excluye el negocio con redes' (
        @($sinRedes.Cuerpo | Where-Object { $_.id -eq $id }).Count -eq 0
    )
    $sinTel = Pedir 'GET' '/api/negocios?sin_telefono=true&incluir_prueba=false&limite=500'
    Comprobar 'Filtro sin_telefono excluye el negocio con WhatsApp web' (
        @($sinTel.Cuerpo | Where-Object { $_.id -eq $id }).Count -eq 0
    )

    # --- 5. Auditoria web sin sitio ---
    $auditar = Pedir 'POST' "/api/negocios/$id/auditar-web"
    Comprobar 'Auditar negocio sin web devuelve 200' ($auditar.Codigo -eq 200) "Codigo: $($auditar.Codigo)"
    Comprobar 'Negocio sin web queda como sin_web' ($auditar.Cuerpo.web_estado -eq 'sin_web') "estado=$($auditar.Cuerpo.web_estado)"
    $filtroSinWeb = Pedir 'GET' '/api/negocios?web_estado=sin_web&incluir_prueba=false&limite=500'
    Comprobar 'Filtro web_estado=sin_web incluye el negocio' (
        @($filtroSinWeb.Cuerpo | Where-Object { $_.id -eq $id }).Count -eq 1
    )

    # --- 6. Zona sin coordenadas da error claro ---
    $altaSinCoord = Pedir 'POST' '/api/negocios' (@{
        nombre    = $nombreSinCoord
        categoria = 'Restaurante'
        ciudad    = 'Montevideo'
        fuente    = 'manual'
    } | ConvertTo-Json)
    if ($altaSinCoord.Codigo -eq 201) {
        $creados += $altaSinCoord.Cuerpo.id
        $zonaMal = Pedir 'POST' "/api/negocios/$($altaSinCoord.Cuerpo.id)/analizar-zona"
        Comprobar 'Analizar zona sin coordenadas devuelve 400' ($zonaMal.Codigo -eq 400) "Codigo: $($zonaMal.Codigo)"
        Comprobar 'El error de zona explica que faltan coordenadas' (
            [string]$zonaMal.Cuerpo.detail -match 'coordenadas'
        ) "detalle=$($zonaMal.Cuerpo.detail)"
    } else {
        Comprobar 'Crear negocio sin coordenadas para probar error' $false "Codigo: $($altaSinCoord.Codigo)"
    }

    $zona404 = Pedir 'POST' '/api/negocios/999999/analizar-zona'
    Comprobar 'Analizar zona de negocio inexistente devuelve 404' ($zona404.Codigo -eq 404) "Codigo: $($zona404.Codigo)"

    # --- 7. Exportacion Excel ---
    $excel = Pedir 'GET' '/api/negocios/exportar.xlsx'
    Comprobar 'Exportar Excel devuelve 200' ($excel.Codigo -eq 200) "Codigo: $($excel.Codigo)"
    Comprobar 'El Excel descargado tiene contenido' ($excel.Largo -gt 1000) "Bytes: $($excel.Largo)"
} finally {
    foreach ($creado in $creados) {
        Pedir 'DELETE' "/api/negocios/$creado" | Out-Null
    }
}

# --- 8. Verificar limpieza ---
$quedo = 0
foreach ($creado in $creados) {
    $r = Pedir 'GET' "/api/negocios/$creado"
    if ($r.Codigo -ne 404) { $quedo++ }
}
Comprobar 'Los negocios temporales se eliminaron' ($quedo -eq 0) "Quedaron: $quedo"

Write-Host ""
Write-Host "Resultado: $($total - $fallos)/$total pruebas OK" -ForegroundColor Cyan
if ($fallos -gt 0) { exit 1 }
