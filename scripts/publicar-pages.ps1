# Publica la vitrina de modelos en GitHub Pages (rama gh-pages).
# Uso: .\scripts\publicar-pages.ps1
# No publica el panel privado: GitHub Pages solo sirve archivos estáticos.

$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
Set-Location $raiz

$remoto = (git remote get-url origin).Trim()
if (-not $remoto) { throw 'No hay remoto "origin" configurado.' }
$usuario = (git config user.name); if (-not $usuario) { $usuario = 'Matt31101' }
$correo = (git config user.email); if (-not $correo) { $correo = 'matt31101@users.noreply.github.com' }

if (-not (Test-Path 'vitrina\index.html')) { throw 'Falta vitrina\index.html.' }

Write-Host '1/3 Armando la carpeta del sitio...'
$temporal = Join-Path ([System.IO.Path]::GetTempPath()) ("pages-agencia-" + [guid]::NewGuid().ToString('N'))
New-Item $temporal -ItemType Directory | Out-Null
Copy-Item (Join-Path $raiz 'vitrina\index.html') (Join-Path $temporal 'index.html') -Force
Copy-Item (Join-Path $raiz 'frontend\public\preview-*.html') $temporal -Force
New-Item (Join-Path $temporal '.nojekyll') -ItemType File -Force | Out-Null

Push-Location $temporal
try {
  git init -q
  git checkout -q -b gh-pages
  git add -A
  git -c "user.name=$usuario" -c "user.email=$correo" commit -q -m 'Publicar vitrina de modelos'
  Write-Host '2/3 Subiendo la rama gh-pages...'
  git push --force $remoto gh-pages
  if ($LASTEXITCODE -ne 0) { throw 'El push de gh-pages falló.' }
} finally {
  Pop-Location
  Remove-Item $temporal -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host '3/3 Listo. Vitrina: https://matt31101.github.io/agencia-web-ia/'
Write-Host 'GitHub puede tardar uno o dos minutos en actualizar la versión publicada.'
