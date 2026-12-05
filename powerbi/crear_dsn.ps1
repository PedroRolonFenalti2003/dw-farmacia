# Crea o actualiza el DSN ODBC de 64 bits DWF_XE (sin contrasena). Sistema si es admin; si no, usuario.
$ErrorActionPreference = 'Stop'
$name = 'DWF_XE'
$attrs = @('ServerName=XE', 'UserID=DWF_BI')
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrator')
$tipo = if ($admin) { 'System' } else { 'User' }
if (-not $admin) { Write-Warning 'Sin permisos de administrador: se crea DSN de USUARIO.' }
$ex = Get-OdbcDsn -Name $name -DsnType $tipo -Platform '64-bit' -ErrorAction SilentlyContinue
if ($ex) { Remove-OdbcDsn -Name $name -DsnType $tipo -Platform '64-bit' }
Add-OdbcDsn -Name $name -DriverName 'Oracle in XE' -DsnType $tipo -Platform '64-bit' -SetPropertyValue $attrs | Out-Null
Get-OdbcDsn -Name $name -DsnType $tipo -Platform '64-bit' | Format-List Name, DsnType, Platform, DriverName, Attribute
