$pair = "1:1"
$encoded = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($pair))
$headers = @{Authorization = "Basic $encoded"}
Invoke-WebRequest -Uri "https://tour.acetennis.ru/atest-bloki/" -Headers $headers -OutFile "$env:USERPROFILE\Desktop\page2.html" -UseBasicParsing
Write-Host "done"