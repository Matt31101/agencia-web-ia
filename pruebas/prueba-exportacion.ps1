# =========================================================
#  PRUEBA - Exportacion de negocios a Excel
#  Requiere el backend arrancado en http://127.0.0.1:8000
#  Ejecutar:  .\pruebas\prueba-exportacion.ps1
# =========================================================

param([string]$Base = 'http://127.0.0.1:8000')

$fallos = 0
$total = 0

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
Write-Host "  PRUEBA - Exportacion a Excel" -ForegroundColor Cyan
Write-Host "  =============================" -ForegroundColor Cyan
Write-Host ""

$listo = $false
for ($i = 0; $i -lt 20; $i++) {
    try {
        $ping = Invoke-WebRequest -Uri "$Base/api/ping" -UseBasicParsing -TimeoutSec 3
        if ($ping.StatusCode -eq 200) { $listo = $true; break }
    } catch { Start-Sleep -Milliseconds 500 }
}
Comprobar 'El backend responde' $listo
if (-not $listo) { exit 1 }

$tmp = Join-Path $env:TEMP ("negocios_prueba_" + [guid]::NewGuid().ToString('N') + ".xlsx")

try {
    $respuesta = Invoke-WebRequest -Uri "$Base/api/negocios/exportar.xlsx" -UseBasicParsing -TimeoutSec 60
    [IO.File]::WriteAllBytes($tmp, $respuesta.Content)

    Comprobar 'La descarga responde 200' ($respuesta.StatusCode -eq 200) "codigo=$($respuesta.StatusCode)"
    Comprobar 'El tipo de contenido es Excel' ($respuesta.Headers['Content-Type'] -match 'spreadsheetml') "tipo=$($respuesta.Headers['Content-Type'])"
    Comprobar 'Se descarga como archivo adjunto' ($respuesta.Headers['Content-Disposition'] -match 'attachment') "disposicion=$($respuesta.Headers['Content-Disposition'])"
    Comprobar 'El archivo tiene firma ZIP (xlsx)' ($respuesta.Content.Length -gt 1000 -and $respuesta.Content[0] -eq 0x50 -and $respuesta.Content[1] -eq 0x4B) "bytes=$($respuesta.Content.Length)"

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($tmp)
    try {
        $partes = @($zip.Entries | ForEach-Object { $_.FullName })
        foreach ($parte in @('[Content_Types].xml', 'xl/workbook.xml', 'xl/styles.xml', 'xl/worksheets/sheet1.xml', 'xl/worksheets/sheet2.xml', 'xl/worksheets/sheet3.xml')) {
            Comprobar "Existe la parte $parte" ($partes -contains $parte)
        }

        function Leer-Parte([string]$Nombre) {
            $entrada = $zip.GetEntry($Nombre)
            $lector = New-Object IO.StreamReader($entrada.Open())
            try { return $lector.ReadToEnd() } finally { $lector.Close() }
        }

        $workbook = Leer-Parte 'xl/workbook.xml'
        Comprobar 'La hoja Negocios existe' ($workbook -match 'name="Negocios"')
        Comprobar 'La hoja Datos de prueba existe' ($workbook -match 'name="Datos de prueba"')
        Comprobar 'La hoja Resumen existe' ($workbook -match 'name="Resumen"')

        [xml]$hoja1 = Leer-Parte 'xl/worksheets/sheet1.xml'
        [xml]$hoja2 = Leer-Parte 'xl/worksheets/sheet2.xml'
        $filas1 = @($hoja1.worksheet.sheetData.row).Count
        $filas2 = @($hoja2.worksheet.sheetData.row).Count

        $todos = (Invoke-WebRequest -Uri "$Base/api/negocios?limite=500" -UseBasicParsing -TimeoutSec 30).Content | ConvertFrom-Json
        $reales = @($todos | Where-Object { $_.fuente -notin @('ejemplo', 'simulacion') }).Count
        $prueba = @($todos | Where-Object { $_.fuente -in @('ejemplo', 'simulacion') }).Count
        Comprobar 'La hoja Negocios tiene todos los negocios reales + encabezado' ($filas1 -eq ($reales + 1)) "hoja=$filas1 esperado=$($reales + 1)"
        Comprobar 'La hoja Datos de prueba tiene los ejemplos/simulaciones + encabezado' ($filas2 -eq ($prueba + 1)) "hoja=$filas2 esperado=$($prueba + 1)"
        Comprobar 'La hoja incluye la columna Correo electronico' ((Leer-Parte 'xl/worksheets/sheet1.xml') -match 'Correo electr')
    } finally {
        $zip.Dispose()
    }
} catch {
    Comprobar 'La exportacion se completo sin errores' $false $_.Exception.Message
} finally {
    if (Test-Path $tmp) { Remove-Item $tmp -Force }
}

Write-Host ""
if ($fallos -eq 0) {
    Write-Host "  RESULTADO: $total/$total comprobaciones OK" -ForegroundColor Green
    exit 0
} else {
    Write-Host "  RESULTADO: $($total - $fallos)/$total OK, $fallos fallo(s)" -ForegroundColor Red
    exit 1
}
