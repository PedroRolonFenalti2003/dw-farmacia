# Copia context/ y process/ entre el repo (etl/talend/DW_FARMACIA) y el workspace de Talend.
# Uso: .\sincronizar.ps1 -HaciaWorkspace   (repo -> workspace)
#      .\sincronizar.ps1 -DesdeWorkspace   (workspace -> repo)
# Se niega a correr si la Studio esta abierta.
param([switch]$HaciaWorkspace, [switch]$DesdeWorkspace)
$ErrorActionPreference = 'Stop'
if ($HaciaWorkspace -eq $DesdeWorkspace) { throw 'Indica exactamente uno: -HaciaWorkspace o -DesdeWorkspace' }
if (Get-Process | Where-Object { $_.Name -like 'TOS_DI*' }) { throw 'Talend Studio esta abierta: cierrala primero.' }
$repo = Join-Path $PSScriptRoot 'DW_FARMACIA'
$ws   = 'C:\Program Files (x86)\TOS_DI-8.0.1\studio\workspace\DW_FARMACIA'
if (-not (Test-Path "$ws\talend.project")) { throw "No existe el proyecto DW_FARMACIA en $ws (crealo en la Studio)." }
foreach ($d in 'context', 'process') {
  if ($HaciaWorkspace) { $src = "$repo\$d"; $dst = "$ws\$d" } else { $src = "$ws\$d"; $dst = "$repo\$d" }
  New-Item -ItemType Directory -Force $dst | Out-Null
  # solo .item/.properties; no toca .screenshot ni otros archivos de la Studio
  Get-ChildItem $src -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -in '.item', '.properties' } | Copy-Item -Destination $dst -Force
}
'Sincronizado ' + $(if ($HaciaWorkspace) { 'repo -> workspace' } else { 'workspace -> repo' })
