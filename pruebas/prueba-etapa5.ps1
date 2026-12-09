# =========================================================
#  PRUEBA AUTOMATICA - ETAPA 5 (analisis con IA)
#  Requiere el backend arrancado y GEMINI_API_KEY en backend\.env
#  Ejecutar:  .\pruebas\prueba-etapa5.ps1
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
Write-Host "  PRUEBA ETAPA 5 - Analisis con IA" -ForegroundColor Cyan
Write-Host "  ================================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

# --- 1. La IA esta configurada ---
$estado = Pedir 'GET' '/api/analisis/estado'
Comprobar 'El endpoint de estado responde' ($estado.Codigo -eq 200) "Codigo: $($estado.Codigo)"
Comprobar 'La clave de IA esta configurada' ($estado.Cuerpo.ia_configurada -eq $true) "ia_configurada=$($estado.Cuerpo.ia_configurada)"
Comprobar 'Hay un modelo de IA definido' (-not [string]::IsNullOrWhiteSpace($estado.Cuerpo.modelo)) "modelo=$($estado.Cuerpo.modelo)"
if ($estado.Cuerpo.ia_configurada -ne $true) {
    Write-Host "  Configura GEMINI_API_KEY en backend\.env y reinicia el backend." -ForegroundColor DarkYellow
    exit 1
}

# --- 2. Elegir negocios de ejemplo (estables) ---
[void](Pedir 'POST' '/api/negocios/datos-ejemplo')
$negocios = Pedir 'GET' '/api/negocios?limite=500'
$sinWeb = @($negocios.Cuerpo | Where-Object { $_.fuente -eq 'ejemplo' -and -not $_.sitio_web }) | Select-Object -First 1
$conWeb = @($negocios.Cuerpo | Where-Object { $_.fuente -eq 'ejemplo' -and $_.sitio_web }) | Select-Object -First 1
Comprobar 'Hay un negocio de ejemplo sin web' ($null -ne $sinWeb) "id=$($sinWeb.id)"
Comprobar 'Hay un negocio de ejemplo con web' ($null -ne $conWeb) "id=$($conWeb.id)"
if (-not $sinWeb -or -not $conWeb) { exit 1 }

# --- 3. Analizar un negocio SIN web ---
Write-Host "          (consultando Gemini real, puede tardar unos segundos...)" -ForegroundColor DarkGray
$historialAntes = @((Pedir 'GET' ("/api/negocios/" + $sinWeb.id + "/analisis")).Cuerpo).Count
$informe = Pedir 'POST' ("/api/negocios/" + $sinWeb.id + "/analisis")

if ($informe.Codigo -eq 429 -or $informe.Codigo -eq 502 -or $informe.Codigo -eq 503) {
    $script:omitidas++
    Write-Host "  [OMITE] Analisis con IA: servicio externo no disponible en este momento" -ForegroundColor DarkYellow
    if ($informe.Cuerpo.detail.mensaje) {
        Write-Host ("          mensaje: " + $informe.Cuerpo.detail.mensaje) -ForegroundColor DarkGray
    }
} else {
    Comprobar 'Analizar un negocio sin web devuelve 201' ($informe.Codigo -eq 201) "Codigo: $($informe.Codigo)"
    $cuerpo = $informe.Cuerpo

    Comprobar 'El puntaje esta entre 0 y 100' ($cuerpo.puntaje -ge 0 -and $cuerpo.puntaje -le 100) "puntaje=$($cuerpo.puntaje)"
    Comprobar 'Sin web el puntaje es de oportunidad alta (>= 90)' ($cuerpo.puntaje -ge 90) "puntaje=$($cuerpo.puntaje)"
    Comprobar 'El nivel de oportunidad es "alto"' ($cuerpo.nivel_oportunidad -eq 'alto') "nivel=$($cuerpo.nivel_oportunidad)"
    Comprobar 'El resumen tiene contenido' ($cuerpo.resumen.Length -ge 20) "largo=$($cuerpo.resumen.Length)"
    Comprobar 'Trae fortalezas' (@($cuerpo.fortalezas).Count -ge 1) "cantidad=$(@($cuerpo.fortalezas).Count)"
    Comprobar 'Trae debilidades' (@($cuerpo.debilidades).Count -ge 1) "cantidad=$(@($cuerpo.debilidades).Count)"
    Comprobar 'Trae oportunidades' (@($cuerpo.oportunidades).Count -ge 1) "cantidad=$(@($cuerpo.oportunidades).Count)"
    Comprobar 'Trae servicios recomendados' (@($cuerpo.servicios_recomendados).Count -ge 1) "cantidad=$(@($cuerpo.servicios_recomendados).Count)"
    Comprobar 'Trae un precio sugerido' (-not [string]::IsNullOrWhiteSpace($cuerpo.precio_sugerido)) "precio=$($cuerpo.precio_sugerido)"
    Comprobar 'El informe dice que no tiene web' ($cuerpo.datos_tecnicos.tiene_web -eq $false) "tiene_web=$($cuerpo.datos_tecnicos.tiene_web)"
    Comprobar 'El informe guarda el modelo usado' (-not [string]::IsNullOrWhiteSpace($cuerpo.modelo)) "modelo=$($cuerpo.modelo)"

    # --- 4. Historial y estado del negocio ---
    $historial = Pedir 'GET' ("/api/negocios/" + $sinWeb.id + "/analisis")
    $cantidadHistorial = @($historial.Cuerpo).Count
    Comprobar 'El informe queda en el historial' ($historial.Codigo -eq 200 -and $cantidadHistorial -eq ($historialAntes + 1)) "antes=$historialAntes despues=$cantidadHistorial"
    Comprobar 'El historial devuelve primero el informe nuevo' ($historial.Cuerpo[0].id -eq $cuerpo.id) "primero=$($historial.Cuerpo[0].id) nuevo=$($cuerpo.id)"

    $detalle = Pedir 'GET' ("/api/negocios/" + $sinWeb.id)
    Comprobar 'El negocio queda marcado como analizado' ($detalle.Cuerpo.estado_analisis -eq 'analizado') "estado=$($detalle.Cuerpo.estado_analisis)"
    Comprobar 'El potencial del negocio coincide con el informe' ($detalle.Cuerpo.potencial -eq $cuerpo.nivel_oportunidad) "potencial=$($detalle.Cuerpo.potencial) nivel=$($cuerpo.nivel_oportunidad)"
    Comprobar 'El listado trae el ultimo puntaje' ($detalle.Cuerpo.puntaje_oportunidad -eq $cuerpo.puntaje) "puntaje=$($detalle.Cuerpo.puntaje_oportunidad)"

    # --- 5. Analizar un negocio CON web (auditoria real) ---
    $informeWeb = Pedir 'POST' ("/api/negocios/" + $conWeb.id + "/analisis")
    if ($informeWeb.Codigo -eq 201) {
        $web = $informeWeb.Cuerpo.datos_tecnicos
        Comprobar 'Analizar un negocio con web devuelve 201' $true
        Comprobar 'La auditoria detecta que tiene web' ($web.tiene_web -eq $true) "tiene_web=$($web.tiene_web)"
        Comprobar 'La auditoria guarda la direccion revisada' (-not [string]::IsNullOrWhiteSpace($web.url)) "url=$($web.url)"
        Comprobar 'La auditoria guarda un estado HTTP o un error claro' (($null -ne $web.estado_http) -or (-not [string]::IsNullOrWhiteSpace($web.error))) "http=$($web.estado_http) error=$($web.error)"
        Comprobar 'El puntaje del negocio con web esta entre 0 y 100' ($informeWeb.Cuerpo.puntaje -ge 0 -and $informeWeb.Cuerpo.puntaje -le 100) "puntaje=$($informeWeb.Cuerpo.puntaje)"
    } else {
        Comprobar 'Analizar un negocio con web devuelve 201' $false "Codigo: $($informeWeb.Codigo)"
    }

    # --- 6. Volver a analizar no rompe nada (historial, no duplicado) ---
    $antesRepetir = @((Pedir 'GET' ("/api/negocios/" + $sinWeb.id + "/analisis")).Cuerpo).Count
    $repetido = Pedir 'POST' ("/api/negocios/" + $sinWeb.id + "/analisis")
    $despuesRepetir = @((Pedir 'GET' ("/api/negocios/" + $sinWeb.id + "/analisis")).Cuerpo).Count
    Comprobar 'Volver a analizar agrega un informe nuevo al historial' ($repetido.Codigo -eq 201 -and $despuesRepetir -eq ($antesRepetir + 1)) "antes=$antesRepetir despues=$despuesRepetir codigo=$($repetido.Codigo)"
}

# --- 7. Errores claros ---
$inexistente = Pedir 'POST' '/api/negocios/999999/analisis'
Comprobar 'Analizar un negocio inexistente da 404' ($inexistente.Codigo -eq 404) "Codigo: $($inexistente.Codigo)"
$historialInexistente = Pedir 'GET' '/api/negocios/999999/analisis'
Comprobar 'El historial de un negocio inexistente da 404' ($historialInexistente.Codigo -eq 404) "Codigo: $($historialInexistente.Codigo)"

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
