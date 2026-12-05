# Cuenta filas de las 9 vistas V_* con DWF_BI por el DSN DWF_XE. Exit 0 si todas OK, 1 si no.
$ErrorActionPreference = 'Stop'
$cfg = Join-Path $PSScriptRoot '..\config\oracle.local.properties'
$linea = Get-Content $cfg | Where-Object { $_ -match '^bi_password=' } | Select-Object -First 1
if (-not $linea) { Write-Host 'FALLA: falta bi_password en oracle.local.properties'; exit 1 }
$pwd = $linea.Substring($linea.IndexOf('=') + 1)
$vistas = 'V_DIM_TIEMPO','V_DIM_FABRICANTE','V_DIM_MEDICAMENTO','V_DIM_ESTADO','V_DIM_PRESCRIPTOR',
          'V_FACT_PRESCRIPCION','V_FACT_PERFIL_PRESCRIPTOR','V_FACT_PRESCRIPCION_ESTADO','V_FACT_GASTO_MEDICAMENTO'
$fallas = 0
$cn = New-Object System.Data.Odbc.OdbcConnection("DSN=DWF_XE;UID=DWF_BI;PWD=$pwd")
try { $cn.Open() } catch { Write-Host 'FALLA conexion DSN=DWF_XE'; exit 1 }
foreach ($v in $vistas) {
    try {
        $cmd = $cn.CreateCommand(); $cmd.CommandText = "SELECT COUNT(*) FROM DWF_DW.$v"
        Write-Host "OK $v $($cmd.ExecuteScalar())"
    } catch { Write-Host "FALLA $v"; $fallas++ }
}
$cn.Close()
if ($fallas) { exit 1 }
