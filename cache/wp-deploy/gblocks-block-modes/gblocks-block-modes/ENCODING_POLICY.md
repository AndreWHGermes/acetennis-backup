# Encoding Policy

All project files must use `UTF-8` without BOM and `LF` line endings.

## Mandatory workflow before any edit

1. Verify file encoding is UTF-8 without BOM.
2. Verify text is readable (no mojibake like `Р...`, `Ð...`, `Ñ...`, or `????`).
3. Only after that, apply edits.

## Mandatory workflow after any edit

1. Save edited files in UTF-8 without BOM.
2. Re-check that Cyrillic/UI text is still readable.
3. Run syntax checks (`php -l` for PHP files) when available.

## Windows PowerShell note (critical)

In Windows PowerShell 5.x, avoid `Set-Content -Encoding utf8` for PHP/JS files because it may write UTF-8 with BOM.

Use no-BOM save instead:

```powershell
$path = '.\\gblocks-block-modes.php'
$text = Get-Content -Raw $path
$enc = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($path, $text, $enc)
```

## Recommended editor defaults

- `.editorconfig` in repo root
- `.vscode/settings.json` with UTF-8, no auto-guessing
- `.gitattributes` forcing UTF-8 working-tree encoding

## Quick checks

```powershell
# BOM check (must NOT start with EF BB BF)
$bytes = [System.IO.File]::ReadAllBytes('.\\gblocks-block-modes.php')
($bytes[0..2] | ForEach-Object { $_.ToString('X2') }) -join ' '

# mojibake heuristics
Get-Content -Raw .\gblocks-block-modes.php | Select-String -Pattern 'Р.|Ð|Ñ|\?\?\?'
```
