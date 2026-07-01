param(
    [string[]]$Files = @(
        '.\gblocks-block-modes.php',
        '.\assets\editor.js',
        '.\assets\admin.js'
    )
)

$hasIssues = $false

foreach ($file in $Files) {
    if (-not (Test-Path $file)) {
        Write-Host "[MISS] $file"
        $hasIssues = $true
        continue
    }

    $raw = Get-Content -Raw $file
    if ($raw -match 'Р.|�') {
        Write-Host "[WARN] Potential mojibake: $file"
        $hasIssues = $true
    } else {
        Write-Host "[OK]   $file"
    }
}

if ($hasIssues) {
    exit 1
}

exit 0
