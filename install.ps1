# Instala por usuario e preserva o destino do atalho nas atualizacoes.
$ErrorActionPreference = "Stop"
$source = Join-Path $PSScriptRoot "dist\MotorLab"
$base = [Environment]::GetFolderPath("LocalApplicationData")
$programs = Join-Path $base "Programs"
$target = Join-Path $programs "MotorLab"
$exe = Join-Path $target "MotorLab.exe"
$link = Join-Path ([Environment]::GetFolderPath("DesktopDirectory")) "MotorLab.lnk"
$shell = New-Object -ComObject WScript.Shell
if ((Test-Path -LiteralPath $link) -and $shell.CreateShortcut($link).TargetPath -ne $exe) {
    throw "Ja existe outro atalho MotorLab na area de trabalho."
}
if (!(Test-Path "$source\MotorLab.exe") -or !(Test-Path "$source\_internal\python313.dll")) {
    throw "Pacote incompleto. Execute build.ps1 com Python 3.13."
}
if (Get-Process -Name MotorLab -ErrorAction SilentlyContinue) {
    throw "Feche o MotorLab antes de instalar."
}
$null = New-Item -ItemType Directory -Path $programs -Force
$staging = Join-Path $programs ("MotorLab-" + [guid]::NewGuid())
$backup = $null
Copy-Item -LiteralPath $source -Destination $staging -Recurse
if ((Get-FileHash "$staging\MotorLab.exe").Hash -ne (Get-FileHash "$source\MotorLab.exe").Hash) {
    throw "Copia incompleta."
}
if (Test-Path -LiteralPath $target) {
    $current = Get-Item -LiteralPath $target
    if ($current.FullName -ne $target -or $current.LinkType -or !(Test-Path "$target\.motorlab-install")) {
        throw "Destino existente nao reconhecido. Nenhum arquivo foi substituido."
    }
    $backup = "MotorLab-backup-" + (Get-Date -Format "yyyyMMdd-HHmmss")
    Rename-Item -LiteralPath $target -NewName $backup
}
try {
    Rename-Item -LiteralPath $staging -NewName "MotorLab"
} catch {
    if ($backup) { Rename-Item -LiteralPath (Join-Path $programs $backup) -NewName "MotorLab" }
    throw
}
Set-Content -LiteralPath "$target\.motorlab-install" -Value "MotorLab" -Encoding ascii
if (!(Test-Path -LiteralPath $link)) {
    $shortcut = $shell.CreateShortcut($link)
    $shortcut.TargetPath = $exe
    $shortcut.WorkingDirectory = $target
    $shortcut.IconLocation = "$exe,0"
    $shortcut.Save()
}
Write-Output $exe
Write-Output $link
