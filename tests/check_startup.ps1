# Dez processos sucessivos no Windows. Cada processo recebe perfil de teste.
param([string]$Executable)
if (!$Executable) {
    $link = Join-Path ([Environment]::GetFolderPath("DesktopDirectory")) "MotorLab.lnk"
    $Executable = (New-Object -ComObject WScript.Shell).CreateShortcut($link).TargetPath
}
$ErrorActionPreference = "Stop"
$exe = (Resolve-Path -LiteralPath $Executable).Path
$csv = Join-Path $env:TEMP ("MotorLab-start-" + [guid]::NewGuid() + ".csv")
Write-Output $csv
for ($i = 1; $i -le 10; $i++) {
    $before = Get-Date
    $p = Start-Process -FilePath $exe -ArgumentList "--test-startup" -PassThru -WindowStyle Hidden -WorkingDirectory $env:TEMP
    $peak = 0
    while (!$p.WaitForExit(100)) {
        if (((Get-Date) - $before).TotalSeconds -gt 100) { throw "Timeout PID $($p.Id)" }
        $p.Refresh()
        if (!$p.HasExited) { $peak = [Math]::Max([long]$peak, $p.PeakWorkingSet64) }
    }
    $p.WaitForExit()
    $log = Get-ChildItem "$env:TEMP\MotorLab-Windows-*\diagnostico.log" -File |
        Where-Object LastWriteTime -ge $before | Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    $residual = Get-Process -Id $p.Id -ErrorAction SilentlyContinue
    if (!$log -or (Get-Content -LiteralPath $log.FullName -Tail 1) -ne 'OK' -or
        $p.ExitCode -ne 0 -or $residual) { throw "Falha no ciclo $i, PID $($p.Id)" }
    $result = [pscustomobject]@{
        cycle = $i
        pid = $p.Id
        exit = $p.ExitCode
        peak_bytes = $peak
        milliseconds = [int]((Get-Date) - $before).TotalMilliseconds
        log = $log.FullName
    }
    $result | Export-Csv -NoTypeInformation -Append -Path $csv -Encoding UTF8
    Write-Output "OK $i PID $($p.Id) peak $peak"
    $p.Dispose()
}
