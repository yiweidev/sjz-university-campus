# Build a Development Editor target, then open the project in UE5.
# Examples: .\Launch.ps1 -EngineRoot 'C:\Games\UE_5.9' -Game
[CmdletBinding()]
param(
    [string]$EngineRoot,
    [switch]$Game,
    [switch]$BuildOnly,
    [switch]$CheckOnly
)
$ErrorActionPreference = 'Stop'
$Project = Join-Path $PSScriptRoot 'CampusWalk.uproject'
$Version = (Get-Content -LiteralPath $Project -Raw | ConvertFrom-Json).EngineAssociation
foreach ($FileName in @('campus.bin','girl.bin','boy.bin','stops.csv')) {
    $File = Get-Item -LiteralPath (Join-Path $PSScriptRoot "Content\CampusData\$FileName")
    if ($File.Length -lt 8) { throw "Missing or incomplete game data $FileName" }
    if ($File.Extension -eq '.bin') {
        $Stream = [System.IO.File]::OpenRead($File.FullName)
        try {
            $Header = New-Object byte[] 4
            $null = $Stream.Read($Header,0,4)
            $Expected = if ($FileName -eq 'campus.bin') {'SCV2','SCV3'} else {'AV02','AV03'}
            $Magic = [System.Text.Encoding]::ASCII.GetString($Header)
            if ($Magic -notin $Expected) {
                throw "Wrong data format in $FileName"
            }
            if ($Magic -eq 'AV03' -and -not (Test-Path -LiteralPath ([IO.Path]::ChangeExtension($File.FullName, 'png')) -PathType Leaf)) {
                throw "Missing PNG texture for $FileName"
            }
        } finally { $Stream.Dispose() }
    }
}
if (-not $EngineRoot) {
    $Reg = "HKLM:\SOFTWARE\EpicGames\Unreal Engine\$Version"
    $RootCandidates = @(
        (Get-ItemProperty -LiteralPath $Reg -Name InstalledDirectory -ErrorAction SilentlyContinue).InstalledDirectory
        "$env:USERPROFILE\Epic Games\UE_$Version"
        "$env:ProgramFiles\Epic Games\UE_$Version"
        "C:\Epic Games\UE_$Version"
        "D:\Epic Games\UE_$Version"
    )
    $Manifest = Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
    if (Test-Path -LiteralPath $Manifest) {
        $Catalog = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json
        $RootCandidates += @($Catalog.InstallationList | Where-Object { $_.AppName -eq "UE_$Version" } |
            Select-Object -ExpandProperty InstallLocation)
    }
    foreach ($Directory in $RootCandidates) {
        if ($Directory -and (Test-Path -LiteralPath (Join-Path $Directory 'Engine\Binaries\Win64\UnrealEditor.exe'))) {
            $EngineRoot = $Directory
            break
        }
    }
}
if (-not $EngineRoot) { throw "UE $Version not found. Specify -EngineRoot with the path containing Engine." }
$Build = Join-Path $EngineRoot 'Engine\Build\BatchFiles\Build.bat'
$Editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
foreach ($Path in @($Build, $Editor)) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Cannot find $Path" }
}
Write-Output "Project: $Project"
Write-Output "Editor: $Editor"
if ($CheckOnly) { return }
$BuildFlags = @('-WaitMutex','-NoUBA')
$ActiveEditors = @(Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" -ErrorAction Stop)
if ($ActiveEditors.Count -and -not ($ActiveEditors | Where-Object { !$_.CommandLine -or $_.CommandLine -like '*CampusWalk*' })) {
    $BuildFlags += '-NoHotReloadFromIDE'
}
& $Build CampusWalkEditor Win64 Development "-Project=$Project" @BuildFlags
if ($LASTEXITCODE -ne 0) { throw "UnrealBuildTool exited with code $LASTEXITCODE" }
if (-not $BuildOnly) {
    $Switches = @('"' + $Project + '"')
    if ($Game) { $Switches += '-game' }
    Start-Process -FilePath $Editor -ArgumentList $Switches
}
