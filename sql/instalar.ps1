# Instala el modelo fisico del DW Farmacia en Oracle XE (Hito B).
#   instalar.ps1               instala (falla si ya existe)
#   instalar.ps1 -Reinstalar   desinstala (99_desinstalar.sql) e instala
#   instalar.ps1 -Probar       solo corre las pruebas; con -Reinstalar, instala y prueba
# Requiere autenticacion del SO para "/ as sysdba". Contrasenas por stdin. Codigo de salida != 0 si algo falla.
param([switch]$Reinstalar, [switch]$Probar)

$ErrorActionPreference = 'Stop'
$raiz    = Split-Path -Parent $PSScriptRoot
$cfg     = Join-Path $raiz 'config\oracle.local.properties'
$ejemplo = Join-Path $raiz 'config\oracle.example.properties'
$sqlplus = 'C:\oraclexe\app\oracle\product\11.2.0\server\bin\sqlplus.exe'
$env:NLS_LANG = 'AMERICAN_AMERICA.AL32UTF8'
Set-Location $raiz

function New-Clave {
    $alfa = [char[]]'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    $alnum = [char[]]'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    $rng = New-Object System.Security.Cryptography.RNGCryptoServiceProvider
    $b = New-Object byte[] 16
    $rng.GetBytes($b)
    $s = [string]$alfa[$b[0] % $alfa.Length]          # empieza con letra
    for ($i = 1; $i -lt 16; $i++) { $s += $alnum[$b[$i] % $alnum.Length] }
    $s
}

# Genera config/oracle.local.properties solo si no existe.
if (-not (Test-Path $cfg)) {
    $lineas = Get-Content $ejemplo | ForEach-Object {
        if ($_ -match '^(stg|dw|bi)_password=$') { $_ + (New-Clave) } else { $_ }
    }
    [IO.File]::WriteAllLines($cfg, [string[]]$lineas, (New-Object Text.UTF8Encoding($false)))
    Write-Host "Creado $cfg"
}

$p = @{}
Get-Content $cfg | Where-Object { $_ -match '^[^#=\s][^=]*=' } | ForEach-Object {
    $k, $v = $_ -split '=', 2
    $p[$k.Trim()] = $v.Trim()
}
foreach ($k in 'stg_password', 'dw_password', 'bi_password') {
    if (-not $p[$k]) { throw "Falta $k en $cfg" }
}

# Ejecuta sqlplus /nolog leyendo los comandos por stdin: las contrasenas no pasan por argv.
# $buscarErrores: ademas del codigo de salida, busca ORA-/SP2- en la salida.
function Invoke-Sql([string]$comandos, [bool]$buscarErrores) {
    # sqlplus 11.2 lee un BOM falso en la primera linea de stdin y la rechaza (SP2-0042): se envia una linea
    # en blanco como sacrificio y se descarta de la salida la linea con ese caracter (U+FEFF).
    $psi = New-Object Diagnostics.ProcessStartInfo $sqlplus, '-S /nolog'
    $psi.UseShellExecute = $false
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $proc = [Diagnostics.Process]::Start($psi)
    $bytes = [Text.Encoding]::ASCII.GetBytes("`n" + $comandos + "`nEXIT`n")
    $proc.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
    $proc.StandardInput.Close()
    $salida = ($proc.StandardOutput.ReadToEnd() -split "`r?`n") | Where-Object { $_ -notmatch [string][char]0xFEFF }
    $proc.WaitForExit()
    $salida | ForEach-Object { Write-Host $_ }
    if ($proc.ExitCode -ne 0) { throw "sqlplus termino con codigo $($proc.ExitCode)" }
    if ($buscarErrores -and ($salida -match 'ORA-|SP2-|compilation errors|Warning:')) {
        throw 'La salida contiene errores (ORA-/SP2-/compilacion)'
    }
}
$destino = '//{0}:{1}/{2}' -f $p.ora_host, $p.ora_port, $p.ora_service
$defines = @"
WHENEVER SQLERROR EXIT FAILURE
DEFINE p_stg = $($p.stg_password)
DEFINE p_dw = $($p.dw_password)
DEFINE p_bi = $($p.bi_password)
DEFINE ora_host = $($p.ora_host)
DEFINE ora_port = $($p.ora_port)
DEFINE ora_service = $($p.ora_service)
CONNECT / AS SYSDBA
"@

if ($Reinstalar) {
    Write-Host '== Desinstalando =='
    Invoke-Sql "$defines`n@sql\99_desinstalar.sql" $true
}
if (-not $Probar -or $Reinstalar) {
    Write-Host '== Instalando =='
    Invoke-Sql "$defines`n@sql\00_instalar.sql" $true
}
if ($Probar) {
    Write-Host '== Probando (DBA) =='
    Invoke-Sql "$defines`n@sql\tests\verificar_ddl.sql" $false
    Write-Host '== Probando (sesion DWF_BI) =='
    Invoke-Sql ("WHENEVER SQLERROR EXIT FAILURE`nCONNECT {0}/{1}@{2}`n@sql\tests\verificar_bi.sql" -f $p.bi_user, $p.bi_password, $destino) $false
}
Write-Host 'Listo.'
