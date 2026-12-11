# Builds and runs CS:APP Practice Problems 10.1, 10.2, 10.5 (MSYS2 MinGW-w64 gcc first on PATH).
$env:PATH = "D:\Programas\msys64\mingw64\bin;$env:PATH"
Set-Location $PSScriptRoot
Set-Content -NoNewline -Encoding ascii foo.txt "foo"
Set-Content -NoNewline -Encoding ascii baz.txt "baz"
Set-Content -NoNewline -Encoding ascii foobar.txt "foobar"
foreach ($p in "pp10_1","pp10_2","pp10_5") { gcc -O2 -Wall -o "$p.exe" "$p.c"; Write-Output "$p -> $(& ".\$p.exe")" }
Remove-Item *.exe, foo.txt, baz.txt, foobar.txt
