# Cuenta en streaming las filas de cada CSV de data/raw por anio y las filas 'West' de provider y provider_drug
# (estado en data/ref/estados_regiones.csv, REGION = West). Parser CSV real (comillas con comas).
# Escribe sql/tests/conteos_fuente.txt (legible) y sql/tests/conteos_fuente.sql (DEFINEs para verificar_etl.sql).
# Uso: powershell -ExecutionPolicy Bypass -File sql\tests\conteos_fuente.ps1      (~18 GB: tarda; correr en segundo plano)
$ErrorActionPreference = 'Stop'
$raiz = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$raw  = Join-Path $raiz 'data\raw'
$west = (Import-Csv (Join-Path $raiz 'data\ref\estados_regiones.csv') | Where-Object { $_.REGION -eq 'West' }).ESTADO_ABREV
if (-not $west) { throw 'estados_regiones.csv no trae estados West' }

Add-Type -ReferencedAssemblies 'Microsoft.VisualBasic' -TypeDefinition @'
using System; using System.Collections.Generic; using Microsoft.VisualBasic.FileIO;
public static class ContarCsv {
  // devuelve {filas, west, malformadas, indiceEstado}; stateCol = nombre de la columna de estado ("" = no contar West)
  public static long[] Contar(string path, string stateCol, string[] west, int esperado) {
    var w = new HashSet<string>(west, StringComparer.Ordinal);
    long filas = 0, nw = 0, mal = 0; int idx = -1;
    using (var p = new TextFieldParser(path, System.Text.Encoding.UTF8)) {
      p.TextFieldType = FieldType.Delimited; p.SetDelimiters(","); p.HasFieldsEnclosedInQuotes = true; p.TrimWhiteSpace = false;
      var h = p.ReadFields();
      if (stateCol != "") {
        idx = Array.FindIndex(h, c => string.Equals(c.Trim(), stateCol, StringComparison.OrdinalIgnoreCase));
        if (idx < 0) throw new Exception("Sin columna " + stateCol + " en " + path);
        if (idx != esperado) throw new Exception("Indice de " + stateCol + " = " + idx + ", esperado " + esperado + " en " + path);
      }
      while (!p.EndOfData) {
        string[] f;
        try { f = p.ReadFields(); } catch (MalformedLineException) { mal++; continue; }
        filas++;
        if (idx >= 0 && idx < f.Length && w.Contains(f[idx].Trim())) nw++;
      }
    }
    return new long[] { filas, nw, mal, idx };
  }
}
'@

$txt = New-Object System.Collections.Generic.List[string]
$def = New-Object System.Collections.Generic.List[string]
$txt.Add('# archivo | anio | filas | filas West | malformadas | indice columna estado   (generado ' + (Get-Date -Format s) + ')')
$def.Add('-- Generado por conteos_fuente.ps1 (' + (Get-Date -Format s) + '). No editar.')
$malTot = 0
foreach ($f in Get-ChildItem $raw -Filter 'partd_*.csv' | Sort-Object Name) {
  if ($f.Name -notmatch '^partd_(.+)_(\d{4})\.csv$') { continue }
  $tipo = $Matches[1]; $anio = $Matches[2]
  switch ($tipo) {
    'prescribers_provider'      { $col = 'Prscrbr_State_Abrvtn'; $esp = 9; $k = 'p' }
    'prescribers_provider_drug' { $col = 'Prscrbr_State_Abrvtn'; $esp = 4; $k = 'pd' }
    'prescribers_geography_drug'{ $col = ''; $esp = -1; $k = 'g' }
    'spending_by_drug'          { $col = ''; $esp = -1; $k = 's' }
    default { continue }
  }
  $t0 = Get-Date
  $r = [ContarCsv]::Contar($f.FullName, $col, [string[]]$west, $esp)
  $txt.Add(('{0} | {1} | {2} | {3} | {4} | {5}' -f $f.Name, $anio, $r[0], $(if ($col) { $r[1] } else { '-' }), $r[2], $r[3]))
  $malTot += $r[2]
  $def.Add("DEFINE src_${k}_total_$anio = $($r[0])")
  if ($col) { $def.Add("DEFINE src_${k}_west_$anio = $($r[1])") }
  Write-Host ('{0}: {1} filas, West {2}, malformadas {3} ({4:n0} s)' -f $f.Name, $r[0], $r[1], $r[2], ((Get-Date) - $t0).TotalSeconds)
}
$def.Add("DEFINE src_malformadas = $malTot")
$txt.Add('# spending_by_drug trae 2021-2024 como columnas: sus filas valen para cada anio de STG_SPENDING_DRUG.')
Set-Content (Join-Path $PSScriptRoot 'conteos_fuente.txt') $txt -Encoding UTF8
Set-Content (Join-Path $PSScriptRoot 'conteos_fuente.sql') $def -Encoding ASCII
'Escrito conteos_fuente.txt y conteos_fuente.sql'
