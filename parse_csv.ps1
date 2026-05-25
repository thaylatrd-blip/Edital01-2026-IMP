$csv = Import-Csv -Path 'newdata.csv'
Write-Output "Rows: $($csv.Count)"
$csv[0] | Format-List *
$pattern = '^(.*?)\s*-\s*.*\(([^)]+)\)\s*$'
$entries = @()
for ($i = 0; $i -lt $csv.Count; $i++) {
    $row = $csv[$i]
    $modcol = $row.'MODALIDADES / TURNO'
    if ([string]::IsNullOrWhiteSpace($modcol)) { continue }
    $vinc = $row."Qua`l o vínculo do candidato à vaga, com o Instituto Meninos do Pôr do Sol?"
    $genero = $row.'Gênero'
    $municipio = $row.'Cidade / Bairro'
    $parts = $modcol -split ',' | ForEach-Object { $_.Trim() } | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
    foreach ($part in $parts) {
        if ($part -match $pattern) {
            $nome = $matches[1].Trim()
            $turno = $matches[2].Trim()
        } else {
            $nome = $part.Trim()
            $turno = ''
            if ($nome.EndsWith(')')) {
                $idx = $nome.LastIndexOf('(')
                if ($idx -gt -1) {
                    $turno = $nome.Substring($idx + 1, $nome.Length - $idx - 2).Trim()
                    $nome = $nome.Substring(0, $idx).Trim()
                }
            }
        }
        $entries += [PSCustomObject]@{
            id = $i
            modalidade = $nome
            turno = $turno
            vinculo = $vinc
            faixa_etaria = ''
            genero = $genero
            municipio = $municipio
        }
    }
}
Write-Output "Parsed entries: $($entries.Count)"
$entries | Select-Object -First 10 | Format-List *
$entries | Group-Object modalidade | Select-Object Count, Name | Sort-Object Name | Format-Table -AutoSize
$entries | Group-Object turno | Select-Object Count, Name | Sort-Object Name | Format-Table -AutoSize
$entries | Group-Object vinculo | Select-Object Count, Name | Sort-Object Name | Format-Table -AutoSize
$entries | Group-Object municipio | Select-Object Count, Name | Sort-Object Name | Format-Table -AutoSize
"" | Out-File -FilePath updated_entries.json -Encoding utf8
$entries | ConvertTo-Json -Depth 4 | Out-File -FilePath updated_entries.json -Encoding utf8
