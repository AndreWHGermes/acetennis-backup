param(
    [string]$Root = ".",
    [switch]$Fix
)

$ErrorActionPreference = "Stop"
$failed = $false
$fixedCount = 0

function Fail($msg) {
    Write-Host "[FAIL] $msg" -ForegroundColor Red
    $script:failed = $true
}

function Ok($msg) {
    Write-Host "[OK] $msg" -ForegroundColor Green
}

$rootPath = (Resolve-Path $Root).Path
$allText = Get-ChildItem -Path $rootPath -Recurse -File -Include *.php,*.css,*.js,*.md,*.txt
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

foreach ($f in $allText) {
    $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
    $hasBom = ($bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191)

    if ($hasBom) {
        if ($Fix) {
            $text = [System.IO.File]::ReadAllText($f.FullName, [System.Text.Encoding]::UTF8)
            [System.IO.File]::WriteAllText($f.FullName, $text, $utf8NoBom)
            $fixedCount++
            Write-Host "[FIX] Removed BOM: $($f.FullName)" -ForegroundColor Cyan
        } else {
            Fail("BOM found: $($f.FullName)")
        }
    }

    if ($f.Extension -eq ".php") {
        $text = [System.IO.File]::ReadAllText($f.FullName, [System.Text.Encoding]::UTF8)
        if (-not $text.TrimStart().StartsWith("<?php")) {
            Fail("PHP file does not start with <?php (after whitespace trim): $($f.FullName)")
        }
    }
}

if ($Fix) {
    Ok("Auto-fix completed. BOM removed in files: $fixedCount")
}

if ($failed) {
    Write-Host "Encoding check failed." -ForegroundColor Red
    exit 1
}

Ok("Encoding check passed: no BOM in scanned files, PHP starts correctly.")
exit 0
