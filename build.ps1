$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    $python = ".\.venv\Scripts\python.exe"
    $external = "external\openMotor"
    if (!(Test-Path "$external\app.py")) { throw "Falta external/openMotor. Consulte README.md." }
    & $python -c "import sys,struct; assert sys.platform=='win32' and sys.version_info[:2]==(3,13) and struct.calcsize('P')==8"
    if ($LASTEXITCODE) { throw "Use Python 3.13 Windows x64." }
    foreach ($form in Get-ChildItem "$external\uilib\views\forms\*.ui") {
        $out = "$external\uilib\views\$($form.BaseName)_ui.py"
        if (!(Test-Path $out)) {
            & $python -m PyQt6.uic.pyuic $form.FullName -o $out
            if ($LASTEXITCODE) { throw "Falha ao gerar $out" }
        }
    }
    $metadata = @()
    foreach ($pin in Get-Content requirements-build.txt) {
        if ($pin -match '^([a-zA-Z0-9_.-]+)==') {
            $metadata += @('--copy-metadata', $Matches[1])
        }
    }
    & $python -m PyInstaller --noconfirm --windowed --onedir --noupx --name MotorLab `
        @metadata --specpath build --paths "$PSScriptRoot\$external" `
        --add-data "$PSScriptRoot\$external\resources:external/openMotor/resources" `
        --add-data "$PSScriptRoot\$external\LICENSE:external/openMotor" `
        --collect-data skimage --collect-data scipy --hidden-import matplotlib.backends.backend_qtagg `
        "$PSScriptRoot\app.py"
    if ($LASTEXITCODE) { throw "Falha no PyInstaller" }
} finally { Pop-Location }
