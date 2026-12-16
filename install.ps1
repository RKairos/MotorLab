# Mantem o atalho e permite atualizar sem fechar um documento pendente.
param([switch]$SideBySide)
$ErrorActionPreference = "Stop"
$source = Join-Path $PSScriptRoot "dist\MotorLab"
$base = [Environment]::GetFolderPath("LocalApplicationData")
$programs = Join-Path $base "Programs"
$target = Join-Path $programs "MotorLab"
$exe = Join-Path $target "MotorLab.exe"
$link = Join-Path ([Environment]::GetFolderPath("DesktopDirectory")) "MotorLab.lnk"
$shell = New-Object -ComObject WScript.Shell
$alternate = Join-Path $programs "MotorLab-Alternativo"
$alternateExe = Join-Path $alternate "MotorLab.exe"
$previous = if (Test-Path -LiteralPath $link) { $shell.CreateShortcut($link).TargetPath }
if ($previous -and $previous -notin @($exe, $alternateExe)) {
    throw "Ja existe outro atalho MotorLab na area de trabalho."
}
if (!(Test-Path "$source\MotorLab.exe") -or !(Test-Path "$source\_internal\python313.dll")) {
    throw "Pacote incompleto. Execute build.ps1 com Python 3.13."
}
$running = @(Get-Process -Name MotorLab -ErrorAction SilentlyContinue)
if ($running.Count -and !$SideBySide) {
    throw "Feche o MotorLab ou use -SideBySide."
}
if ($running.Path -contains $exe) {
    $target = $alternate
    $exe = $alternateExe
}
if ($running.Path -contains $exe) { throw "Ambas as instalacoes estao em uso." }
$leaf = Split-Path -Leaf $target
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
    Rename-Item -LiteralPath $staging -NewName $leaf
} catch {
    if ($backup) { Rename-Item -LiteralPath (Join-Path $programs $backup) -NewName $leaf }
    throw
}
Set-Content -LiteralPath "$target\.motorlab-install" -Value "MotorLab" -Encoding ascii
if ($previous -ne $exe) {
    $shortcut = $shell.CreateShortcut($link)
    $shortcut.TargetPath = $exe
    $shortcut.WorkingDirectory = $target
    $shortcut.IconLocation = "$exe,0"
    $shortcut.Save()
}
Write-Output $exe
Write-Output $link
