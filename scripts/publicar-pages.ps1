# Publica en GitHub Pages la vitrina de modelos y, si hay API configurada,
# también el panel compilado (React) apuntando a esa API.
#
# Uso local (solo vitrina):
#   .\scripts\publicar-pages.ps1
#
# Uso con el panel online (API en Render):
#   $env:VITE_API_URL = 'https://agencia-web-ia.onrender.com'
#   .\scripts\publicar-pages.ps1
#
# GitHub Pages solo sirve archivos: la API necesita su propio servicio.

$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
Set-Location $raiz

$remoto = (git remote get-url origin).Trim()
if (-not $remoto) { throw 'No hay remoto "origin" configurado.' }
$usuario = (git config user.name); if (-not $usuario) { $usuario = 'Matt31101' }
$correo = (git config user.email); if (-not $correo) { $correo = 'matt31101@users.noreply.github.com' }

if (-not (Test-Path 'vitrina\index.html')) { throw 'Falta vitrina\index.html.' }

$api = $env:VITE_API_URL
$basePanel = '/agencia-web-ia/panel/'

Write-Host '1/4 Armando la carpeta del sitio...'
$temporal = Join-Path ([System.IO.Path]::GetTempPath()) ("pages-agencia-" + [guid]::NewGuid().ToString('N'))
New-Item $temporal -ItemType Directory | Out-Null
Copy-Item (Join-Path $raiz 'vitrina\*') $temporal -Recurse -Force
Copy-Item (Join-Path $raiz 'frontend\public\preview-*.html') $temporal -Force
New-Item (Join-Path $temporal '.nojekyll') -ItemType File -Force | Out-Null

if ($api) {
  Write-Host "2/4 Compilando el panel para $api ..."
  $panelDir = Join-Path $temporal 'panel'
  Push-Location (Join-Path $raiz 'frontend')
  try {
    $env:VITE_API_URL = $api
    npx vite build --base=$basePanel --outDir $panelDir --emptyOutDir
    if ($LASTEXITCODE -ne 0) { throw 'El build del panel falló.' }
  } finally {
    Pop-Location
  }
  Copy-Item (Join-Path $panelDir 'index.html') (Join-Path $panelDir '404.html') -Force
  Write-Host '   Panel compilado en /panel/.'
} else {
  Write-Host '2/4 Sin VITE_API_URL: se publica solo la vitrina (sin panel online).'
}

Push-Location $temporal
try {
  git init -q
  git checkout -q -b gh-pages
  git add -A
  git -c "user.name=$usuario" -c "user.email=$correo" commit -q -m 'Publicar vitrina y panel'
  Write-Host '3/4 Subiendo la rama gh-pages...'
  git push --force $remoto gh-pages
  if ($LASTEXITCODE -ne 0) { throw 'El push de gh-pages falló.' }
} finally {
  Pop-Location
  Remove-Item $temporal -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host '4/4 Listo. Vitrina: https://matt31101.github.io/agencia-web-ia/'
if ($api) { Write-Host '   Panel online: https://matt31101.github.io/agencia-web-ia/panel/' }
Write-Host 'GitHub puede tardar uno o dos minutos en actualizar la versión publicada.'
