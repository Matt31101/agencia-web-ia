# =========================================================
#  PRUEBA AUTOMATICA - ETAPA 7 (generador de propuestas)
#  Requiere el backend arrancado.
#  Ejecutar:  .\pruebas\prueba-etapa7.ps1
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
            Codigo      = [int]$r.StatusCode
            Cuerpo      = $obj
            Texto       = $r.Content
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
            Codigo      = $codigo
            Cuerpo      = $obj
            Texto       = ''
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
    param([string]$Nombre, [string]$Categoria, [string]$Sufijo, [string]$SitioWeb = '')
    $cuerpo = @{
        nombre    = $Nombre
        categoria = $Categoria
        direccion = "Calle de Prueba $Sufijo"
        ciudad    = 'Montevideo'
        barrio    = 'Pocitos'
        telefono  = "+598 99 " + (Get-Random -Minimum 100000 -Maximum 999999)
        sitio_web = $SitioWeb
        horarios  = 'Lun a Vie 09:00-18:00'
        fuente    = 'manual'
        notas     = 'Negocio temporal creado por la prueba de la etapa 7'
    } | ConvertTo-Json
    Pedir 'POST' '/api/negocios' $cuerpo
}

function Buscar-Prospecto {
    param([int]$NegocioId)
    $lista = Pedir 'GET' '/api/prospectos'
    if ($lista.Codigo -ne 200) { return $null }
    return @($lista.Cuerpo | Where-Object { $_.negocio_id -eq $NegocioId }) | Select-Object -First 1
}

Write-Host ""
Write-Host "  PRUEBA ETAPA 7 - Generador de propuestas comerciales" -ForegroundColor Cyan
Write-Host "  ====================================================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    $r = Pedir 'GET' '/api/ping'
    if ($r.Codigo -eq 200) { $listo = $true; break }
    Start-Sleep -Milliseconds 500
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

$inicial = Pedir 'GET' '/api/propuestas/estado'
Comprobar 'El resumen de propuestas responde 200' ($inicial.Codigo -eq 200) "Codigo: $($inicial.Codigo)"
Comprobar 'El resumen trae un total numerico' ($null -ne $inicial.Cuerpo.total) "total=$($inicial.Cuerpo.total)"
$propuestasIniciales = [int]$inicial.Cuerpo.total

$sufijo = Get-Date -Format 'HHmmssfff'
$nombre = "Prueba Propuesta $sufijo"

try {
    # --- 1. Crear negocio temporal y comprobar estado inicial ---
    $alta = Nuevo-Negocio -Nombre $nombre -Categoria 'Restaurante' -Sufijo $sufijo
    Comprobar 'Crear negocio temporal devuelve 201' ($alta.Codigo -eq 201) "Codigo: $($alta.Codigo)"
    if ($alta.Codigo -ne 201) { throw 'No se pudo crear el negocio temporal' }
    $id = $alta.Cuerpo.id
    $creados += $id

    $sinPropuesta = Pedir 'GET' "/api/negocios/$id/propuesta"
    Comprobar 'Antes de generar, consultar propuesta devuelve 404' ($sinPropuesta.Codigo -eq 404) "Codigo: $($sinPropuesta.Codigo)"

    $detalleInicial = Pedir 'GET' "/api/negocios/$id"
    Comprobar 'El negocio arranca sin propuesta_id' ($null -eq $detalleInicial.Cuerpo.propuesta_id)
    Comprobar 'El negocio arranca sin fecha_propuesta' ($null -eq $detalleInicial.Cuerpo.fecha_propuesta)

    $prospectoInicial = Buscar-Prospecto -NegocioId $id
    Comprobar 'El negocio tiene un prospecto en estado nuevo' ($null -ne $prospectoInicial -and $prospectoInicial.estado -eq 'nuevo')

    # --- 2. Generar propuesta basica (sin informe IA ni pagina demo) ---
    $gen = Pedir 'POST' "/api/negocios/$id/propuesta"
    Comprobar 'Generar propuesta responde 200' ($gen.Codigo -eq 200) "Codigo: $($gen.Codigo)"
    if ($gen.Codigo -ne 200) { throw 'No se pudo generar la propuesta' }
    $prop = $gen.Cuerpo
    $propuestaId = $prop.id

    Comprobar 'La propuesta trae id positivo' ($propuestaId -gt 0) "id=$propuestaId"
    Comprobar 'La propuesta pertenece al negocio' ($prop.negocio_id -eq $id) "negocio_id=$($prop.negocio_id)"
    Comprobar 'El titulo incluye el nombre del negocio' ($prop.titulo.Contains($nombre)) "titulo=$($prop.titulo)"
    Comprobar 'Sin informe de IA, usa_analisis es falso' ($prop.usa_analisis -eq $false) "usa_analisis=$($prop.usa_analisis)"
    Comprobar 'Sin informe de IA, analisis_id es nulo' ($null -eq $prop.analisis_id)
    Comprobar 'Sin pagina demo, pagina_id es nulo' ($null -eq $prop.pagina_id)
    Comprobar 'Trae lista de problemas' (@($prop.problemas).Count -ge 1) "problemas=$(@($prop.problemas).Count)"
    Comprobar 'Trae texto de solucion' (-not [string]::IsNullOrWhiteSpace($prop.solucion))
    Comprobar 'Trae lista de funcionalidades' (@($prop.funcionalidades).Count -ge 1) "funcionalidades=$(@($prop.funcionalidades).Count)"
    Comprobar 'Sin informe de IA, el precio inicial queda nulo (sin inventar)' ($null -eq $prop.precio) "precio=$($prop.precio)"
    Comprobar 'Trae mensaje comercial con el nombre del negocio' ($prop.mensaje.Contains($nombre))

    # --- 3. Consultar y verificar negocio + resumen + prospecto ---
    $getPorNegocio = Pedir 'GET' "/api/negocios/$id/propuesta"
    Comprobar 'GET /negocios/{id}/propuesta devuelve 200' ($getPorNegocio.Codigo -eq 200) "Codigo: $($getPorNegocio.Codigo)"
    Comprobar 'GET /negocios/{id}/propuesta devuelve el mismo id' ($getPorNegocio.Cuerpo.id -eq $propuestaId)

    $getPorId = Pedir 'GET' "/api/propuestas/$propuestaId"
    Comprobar 'GET /propuestas/{id} devuelve 200' ($getPorId.Codigo -eq 200) "Codigo: $($getPorId.Codigo)"

    $detalleConProp = Pedir 'GET' "/api/negocios/$id"
    Comprobar 'El negocio expone propuesta_id' ($detalleConProp.Cuerpo.propuesta_id -eq $propuestaId) "propuesta_id=$($detalleConProp.Cuerpo.propuesta_id)"
    Comprobar 'El negocio expone fecha_propuesta' ($null -ne $detalleConProp.Cuerpo.fecha_propuesta)

    $estadoDespues = Pedir 'GET' '/api/propuestas/estado'
    Comprobar 'El total de propuestas subio en 1' ($estadoDespues.Cuerpo.total -eq ($propuestasIniciales + 1)) "total=$($estadoDespues.Cuerpo.total)"

    $prospectoGen = Buscar-Prospecto -NegocioId $id
    Comprobar 'El prospecto paso a propuesta_generada' ($prospectoGen.estado -eq 'propuesta_generada') "estado=$($prospectoGen.estado)"

    # --- 4. Editar precio y mensaje con PATCH ---
    $mensajeEditado = "Hola equipo de $nombre, les comparto la propuesta con precio ajustado."
    $patchBody = @{
        precio  = 450
        mensaje = $mensajeEditado
    } | ConvertTo-Json
    $edit = Pedir 'PATCH' "/api/propuestas/$propuestaId" $patchBody
    Comprobar 'PATCH /propuestas/{id} responde 200' ($edit.Codigo -eq 200) "Codigo: $($edit.Codigo)"
    Comprobar 'PATCH guarda el nuevo precio' ([double]$edit.Cuerpo.precio -eq 450) "precio=$($edit.Cuerpo.precio)"
    Comprobar 'PATCH guarda el nuevo mensaje' ($edit.Cuerpo.mensaje -eq $mensajeEditado)

    $reabierta = Pedir 'GET' "/api/negocios/$id/propuesta"
    Comprobar 'Al reabrir persiste el precio guardado' ([double]$reabierta.Cuerpo.precio -eq 450)
    Comprobar 'Al reabrir persiste el mensaje guardado' ($reabierta.Cuerpo.mensaje -eq $mensajeEditado)

    $prospectoEdit = Buscar-Prospecto -NegocioId $id
    Comprobar 'El precio se copia en precio_propuesto del prospecto' ([double]$prospectoEdit.precio_propuesto -eq 450) "precio_propuesto=$($prospectoEdit.precio_propuesto)"

    # Mensaje vacio permitido
    $patchVacio = @{ mensaje = '' } | ConvertTo-Json
    $editVacio = Pedir 'PATCH' "/api/propuestas/$propuestaId" $patchVacio
    Comprobar 'Se permite guardar un mensaje vacio' ($editVacio.Codigo -eq 200 -and $editVacio.Cuerpo.mensaje -eq '')

    # --- 5. Prospecto avanzado no retrocede al regenerar ---
    $subirEstado = Pedir 'PATCH' "/api/prospectos/$($prospectoEdit.id)" (@{ estado = 'contactado' } | ConvertTo-Json)
    Comprobar 'Se puede pasar el prospecto a contactado' ($subirEstado.Codigo -eq 200)

    # --- 6. Crear pagina demo y regenerar propuesta (una sola fila) ---
    $crearPagina = Pedir 'POST' "/api/negocios/$id/pagina"
    Comprobar 'Generar pagina demo devuelve 201' ($crearPagina.Codigo -eq 201) "Codigo: $($crearPagina.Codigo)"
    $paginaId = $crearPagina.Cuerpo.id

    $regen = Pedir 'POST' "/api/negocios/$id/propuesta"
    Comprobar 'Regenerar propuesta responde 200' ($regen.Codigo -eq 200) "Codigo: $($regen.Codigo)"
    Comprobar 'Regenerar conserva el mismo id (sin duplicados)' ($regen.Cuerpo.id -eq $propuestaId) "antes=$propuestaId despues=$($regen.Cuerpo.id)"
    Comprobar 'La propuesta regenerada vincula pagina_id' ($regen.Cuerpo.pagina_id -eq $paginaId) "pagina_id=$($regen.Cuerpo.pagina_id)"
    Comprobar 'La solucion menciona la pagina de demostracion' ($regen.Cuerpo.solucion -match 'demostraci')

    $estadoRegen = Pedir 'GET' '/api/propuestas/estado'
    Comprobar 'Regenerar no crea filas adicionales' ($estadoRegen.Cuerpo.total -eq ($propuestasIniciales + 1))

    $prospectoTrasRegen = Buscar-Prospecto -NegocioId $id
    Comprobar 'El prospecto contactado no retrocede al regenerar' ($prospectoTrasRegen.estado -eq 'contactado') "estado=$($prospectoTrasRegen.estado)"

    # --- 7. Negocio con sitio web sin informe de IA ---
    $altaWeb = Nuevo-Negocio -Nombre "Web Existente $sufijo" -Categoria 'Tienda' -Sufijo "web-$sufijo" -SitioWeb 'https://ejemplo.test'
    Comprobar 'Crear segundo negocio con web devuelve 201' ($altaWeb.Codigo -eq 201)
    if ($altaWeb.Codigo -eq 201) {
        $idWeb = $altaWeb.Cuerpo.id
        $creados += $idWeb
        $propWeb = Pedir 'POST' "/api/negocios/$idWeb/propuesta"
        Comprobar 'Propuesta para negocio con web sin IA responde 200' ($propWeb.Codigo -eq 200)
        Comprobar 'Problemas reflejan que aun falta revisar su web actual' (($propWeb.Cuerpo.problemas -join ' ').Contains('web actual'))
        $borrarWeb = Pedir 'DELETE' "/api/negocios/$idWeb"
        if ($borrarWeb.Codigo -eq 204) {
            $creados = @($creados | Where-Object { $_ -ne $idWeb })
        }
    }

    # --- 8. Con informe de IA (opcional si Gemini responde) ---
    Write-Host "          (probando propuesta con informe de IA; puede tardar unos segundos...)" -ForegroundColor DarkGray
    $informe = Pedir 'POST' "/api/negocios/$id/analisis"
    if ($informe.Codigo -eq 201) {
        $regenIa = Pedir 'POST' "/api/negocios/$id/propuesta"
        Comprobar 'Con informe de IA, la propuesta regenerada responde 200' ($regenIa.Codigo -eq 200)
        Comprobar 'Con informe de IA, usa_analisis pasa a true' ($regenIa.Cuerpo.usa_analisis -eq $true) "usa_analisis=$($regenIa.Cuerpo.usa_analisis)"
        Comprobar 'Con informe de IA, analisis_id coincide' ($regenIa.Cuerpo.analisis_id -eq $informe.Cuerpo.id)
    } else {
        $script:omitidas++
        Write-Host "  [OMITE] Uso del informe de IA: servicio externo no disponible" -ForegroundColor DarkYellow
        if ($informe.Cuerpo.detail.mensaje) {
            Write-Host ("          mensaje: " + $informe.Cuerpo.detail.mensaje) -ForegroundColor DarkGray
        }
    }

    # --- 9. Validaciones y errores (R12) ---
    $negInexPost = Pedir 'POST' '/api/negocios/999999/propuesta'
    Comprobar 'Generar para negocio inexistente da 404' ($negInexPost.Codigo -eq 404) "Codigo: $($negInexPost.Codigo)"

    $negInexGet = Pedir 'GET' '/api/negocios/999999/propuesta'
    Comprobar 'Consultar propuesta de negocio inexistente da 404' ($negInexGet.Codigo -eq 404) "Codigo: $($negInexGet.Codigo)"

    $propInexGet = Pedir 'GET' '/api/propuestas/999999'
    Comprobar 'Detalle de propuesta inexistente da 404' ($propInexGet.Codigo -eq 404) "Codigo: $($propInexGet.Codigo)"

    $propInexPatch = Pedir 'PATCH' '/api/propuestas/999999' (@{ precio = 100 } | ConvertTo-Json)
    Comprobar 'Editar propuesta inexistente da 404' ($propInexPatch.Codigo -eq 404) "Codigo: $($propInexPatch.Codigo)"

    $precioNegativo = Pedir 'PATCH' "/api/propuestas/$propuestaId" (@{ precio = -10 } | ConvertTo-Json)
    Comprobar 'Precio negativo da 422' ($precioNegativo.Codigo -eq 422) "Codigo: $($precioNegativo.Codigo)"

    $mensajeLargo = 'a' * 4005
    $textoLargo = Pedir 'PATCH' "/api/propuestas/$propuestaId" (@{ mensaje = $mensajeLargo } | ConvertTo-Json)
    Comprobar 'Mensaje mayor a 4000 caracteres da 422' ($textoLargo.Codigo -eq 422) "Codigo: $($textoLargo.Codigo)"

    # --- 10. Borrado en cascada ---
    $borrar = Pedir 'DELETE' "/api/negocios/$id"
    Comprobar 'Borrar el negocio principal devuelve 204' ($borrar.Codigo -eq 204) "Codigo: $($borrar.Codigo)"
    if ($borrar.Codigo -eq 204) {
        $creados = @($creados | Where-Object { $_ -ne $id })
        $propBorrada = Pedir 'GET' "/api/propuestas/$propuestaId"
        Comprobar 'Al borrar el negocio, su propuesta da 404' ($propBorrada.Codigo -eq 404) "Codigo: $($propBorrada.Codigo)"
        $paginaBorrada = Pedir 'GET' "/api/paginas/$paginaId/vista"
        Comprobar 'Al borrar el negocio, su pagina da 404' ($paginaBorrada.Codigo -eq 404) "Codigo: $($paginaBorrada.Codigo)"
        $prospectoBorrado = Buscar-Prospecto -NegocioId $id
        Comprobar 'Al borrar el negocio, su prospecto desaparece' ($null -eq $prospectoBorrado)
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

$final = Pedir 'GET' '/api/propuestas/estado'
Comprobar 'El total de propuestas vuelve al inicio' ($final.Cuerpo.total -eq $propuestasIniciales) "inicio=$propuestasIniciales final=$($final.Cuerpo.total)"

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
