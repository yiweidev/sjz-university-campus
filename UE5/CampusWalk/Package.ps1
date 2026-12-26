[CmdletBinding()]
param(
    [string]$EngineRoot = "$env:USERPROFILE\Epic Games\UE_5.9",
    [string]$Archive = (Join-Path $PSScriptRoot '..\Release'),
    [string]$Project = (Join-Path $PSScriptRoot 'CampusWalk.uproject'),
    [switch]$StageOnly
)
$ErrorActionPreference='Stop'
$UAT=Join-Path $EngineRoot 'Engine\Build\BatchFiles\RunUAT.bat'
if (!(Test-Path -LiteralPath $UAT)) { throw 'Pass -EngineRoot with the installed UE 5.9 directory.' }
$Project=(Resolve-Path -LiteralPath $Project).Path
$Archive=[System.IO.Path]::GetFullPath($Archive)
$steps=if ($StageOnly) { @('-skipbuild','-skipcook') } else { @('-build','-cook') }
# AutomationTool talks to the local Zen store on IPv6. Keep loopback direct
# for this build only, while preserving inherited proxy settings on exit.
$oldHttp=$env:HTTP_PROXY
$oldHttps=$env:HTTPS_PROXY
$oldNo=$env:NO_PROXY
try {
    $ext=[uri]'http://example.com'
    $route=[System.Net.WebRequest]::GetSystemWebProxy().GetProxy($ext)
    if ($route -and $route -ne $ext -and !$env:HTTP_PROXY) {
        $env:HTTP_PROXY=$route.AbsoluteUri.TrimEnd('/')
        if (!$env:HTTPS_PROXY) { $env:HTTPS_PROXY=$route.AbsoluteUri.TrimEnd('/') }
    }
    $env:NO_PROXY="localhost,127.0.0.1,::1,[::1],$oldNo".TrimEnd(',')
    & $UAT BuildCookRun "-project=$Project" -target=CampusWalk -platform=Win64 -clientconfig=Shipping -installed -nop4 @steps -stage -pak -iostore -compressed -archive "-archivedirectory=$Archive" -nodebuginfo -prereqs -unattended -utf8output '-UbtArgs=-MaxParallelActions=4 -NoUBA' '-AdditionalCookerOptions=-corelimit=4'
} finally {
    $env:HTTP_PROXY=$oldHttp
    $env:HTTPS_PROXY=$oldHttps
    $env:NO_PROXY=$oldNo
}
if ($LASTEXITCODE -ne 0) {throw "RunUAT failed with exit code $LASTEXITCODE"}
Get-Item -LiteralPath (Join-Path $Archive 'Windows\CampusWalk.exe')
