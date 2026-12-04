
param(
    [ValidateSet('onedir','onefile','todos')]
    [string]$Modo = 'todos'
)

$ErrorActionPreference = 'Stop'

Push-Location $PSScriptRoot

try {
    $raiz = $PSScriptRoot

    $stage = Join-Path $raiz 'build-recursos'
    $icono = Join-Path $raiz 'assets\icono.ico'
    $version = Join-Path $raiz 'version_info.txt'
    $entrada = Join-Path $raiz 'interfaz.py'

    foreach ($archivo in @($icono, $version, $entrada)) {
        if (-not (Test-Path -LiteralPath $archivo -PathType Leaf)) {
            throw "Archivo requerido no encontrado: $archivo"
        }
    }

    New-Item -ItemType Directory -Path $stage -Force | Out-Null

    foreach ($dir in @('config','data','assets')) {
        $origen = Join-Path $raiz $dir
        $target = Join-Path $stage $dir

        if (Test-Path $target) {
            Remove-Item $target -Recurse -Force
        }

        Copy-Item $origen $target -Recurse
    }

    Remove-Item (Join-Path $stage 'config\preferencias_gui.json') `
        -ErrorAction SilentlyContinue

    $modos = if ($Modo -eq 'todos') {
        @('onedir','onefile')
    } else {
        @($Modo)
    }

    foreach ($m in $modos) {
        $work = Join-Path $raiz "build-$m-300"
        $dist = Join-Path $raiz "dist-$m-300"

        New-Item -ItemType Directory -Path $work -Force | Out-Null

        $argsBuild = @(
            '--noconfirm'
            '--clean'
            "--$m"
            '--windowed'
            '--name', 'RetoLecturaAnual'
            '--distpath', $dist
            '--workpath', $work
            '--specpath', $work
            '--icon', $icono
            '--version-file', $version
        )

        foreach ($dir in @('config','data','assets')) {
            $recurso = Join-Path $stage $dir
            $argsBuild += @('--add-data', "$recurso;recursos/$dir")
        }

        Write-Host "`nCompilando modalidad: $m" -ForegroundColor Cyan

        python -m PyInstaller @argsBuild $entrada

        if ($LASTEXITCODE -ne 0) {
            throw "PyInstaller fallo: $m"
        }

        Write-Host "Compilacion completada: $dist" -ForegroundColor Green
    }
}
finally {
    Pop-Location
}
