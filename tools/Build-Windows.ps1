# Windows PowerShell 5.1 or later; no admin required for build itself.
[CmdletBinding()]
param([switch]$Offline)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$cache = Join-Path $env:LOCALAPPDATA 'ImplantMasterBuild'
$logs = Join-Path $root 'build-logs'
New-Item -ItemType Directory -Force -Path $cache,$logs | Out-Null
$log = Join-Path $logs ('build-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.txt')
$started = $false
$ok = $false
function Run-Checked([string]$exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "Failed ($LASTEXITCODE): $exe $($arguments -join ' ')" }
}
function Verified-Zip([string]$url, [string]$name, [string]$hash) {
    $file = Join-Path $cache $name
    if (Test-Path -LiteralPath $file) {
        if ((Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash -eq $hash) { return $file }
        throw "Cached download hash mismatch: $file. Remove that file and retry."
    }
    if ($Offline) { throw "Offline mode: missing $file" }
    $partial = "$file.partial"
    Write-Host "Downloading $name from $url"
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $partial
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $partial).Hash -ne $hash) {
        throw "Download hash mismatch: $partial. File was not executed or extracted."
    }
    Move-Item -LiteralPath $partial -Destination $file
    return $file
}
try {
    Start-Transcript -Path $log | Out-Null
    $started = $true
    Write-Host "Build log: $log"
    if (-not (Test-Path (Join-Path $root 'app\build.gradle'))) { throw 'Extract the complete project ZIP before running.' }
    # Resolve an installed Java 17 or 21 JDK, including Android Studio's JBR.
    $candidates = @($env:JAVA_HOME, "$env:ProgramFiles\Android\Android Studio\jbr")
    $javaCmd = Get-Command java.exe -ErrorAction SilentlyContinue
    if ($javaCmd) { $candidates += (Split-Path -Parent (Split-Path -Parent $javaCmd.Source)) }
    $jdk = $null
    foreach ($candidate in $candidates) {
        if ([string]::IsNullOrWhiteSpace($candidate)) { continue }
        $release = Join-Path $candidate 'release'
        if ((Test-Path $release) -and (Test-Path (Join-Path $candidate 'bin\javac.exe'))) {
            if ((Get-Content -Raw $release) -match '(?m)^JAVA_VERSION="(17|21)(\.|"|-)') { $jdk = $candidate; break }
        }
    }
    if (-not $jdk) {
        throw 'Java 17 or 21 JDK not found. Install Android Studio (includes JBR) or Eclipse Temurin JDK 17, set JAVA_HOME if needed, and run again.'
    }
    $env:JAVA_HOME = $jdk
    $env:Path = "$jdk\bin;$env:Path"
    Write-Host "Java home: $jdk"
    Run-Checked (Join-Path $jdk 'bin\java.exe') @('-version')
    # Use a dedicated SDK to avoid modifying an existing Android Studio SDK.
    $sdk = Join-Path $cache 'sdk'
    $tools = Join-Path $sdk 'cmdline-tools\15859902'
    $manager = Join-Path $tools 'bin\sdkmanager.bat'
    if (-not (Test-Path $manager)) {
        $zip = Verified-Zip 'https://dl.google.com/android/repository/commandlinetools-win-15859902_latest.zip' 'commandlinetools-win-15859902_latest.zip' '90ae805d20434428bffcb699c290860f19bb5f66a67e6b330067e3de801fb04a'
        $stage = Join-Path $cache ('sdk-stage-' + [guid]::NewGuid())
        Expand-Archive -LiteralPath $zip -DestinationPath $stage
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $tools) | Out-Null
        if (Test-Path $tools) { throw "Incomplete SDK tools at $tools. Inspect and remove that folder before retrying." }
        Move-Item -LiteralPath (Join-Path $stage 'cmdline-tools') -Destination $tools
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
    $env:ANDROID_HOME = $sdk
    $env:ANDROID_SDK_ROOT = $sdk
    $platform = Join-Path $sdk 'platforms\android-35\android.jar'
    $signer = Join-Path $sdk 'build-tools\35.0.0\apksigner.bat'
    if (-not ((Test-Path $platform) -and (Test-Path $signer))) {
        if ($Offline) { throw 'Offline mode: Android platform 35 or build-tools 35.0.0 missing.' }
        Write-Host 'Review Android SDK license prompts and accept only if you agree.'
        Run-Checked $manager @("--sdk_root=$sdk",'--licenses')
        Run-Checked $manager @("--sdk_root=$sdk",'platforms;android-35','build-tools;35.0.0','platform-tools')
    }
    if (-not ((Test-Path $platform) -and (Test-Path $signer))) { throw 'Android SDK installation incomplete.' }
    $gradleHome = Join-Path $cache 'gradle-8.9'
    $gradle = Join-Path $gradleHome 'bin\gradle.bat'
    if (-not (Test-Path $gradle)) {
        $zip = Verified-Zip 'https://services.gradle.org/distributions/gradle-8.9-bin.zip' 'gradle-8.9-bin.zip' 'd725d707bfabd4dfdc958c624003b3c80accc03f7037b5122c4b1d0ef15cecab'
        Expand-Archive -LiteralPath $zip -DestinationPath $cache
    }
    if (-not (Test-Path $gradle)) { throw 'Gradle installation incomplete.' }
    # Respect an existing local.properties: stop if its SDK differs from ours.
    $local = Join-Path $root 'local.properties'
    $sdkLine = 'sdk.dir=' + $sdk.Replace('\','/').Replace(':','\:')
    if (Test-Path $local) {
        $existing = Get-Content $local | Where-Object { $_ -match '^sdk\.dir\s*=' }
        if ($existing -and ($existing -ne $sdkLine)) { throw "Existing local.properties points to a different SDK. Back it up or remove sdk.dir and rerun: $local" }
        if (-not $existing) { Add-Content -LiteralPath $local -Value $sdkLine -Encoding ASCII }
    } else { Set-Content -LiteralPath $local -Value $sdkLine -Encoding ASCII }
    $env:GRADLE_USER_HOME = Join-Path $cache 'gradle-user-home'
    Push-Location $root
    try {
        $arguments = @('--no-daemon','--stacktrace',':app:clean',':app:assembleDebug')
        if ($Offline) { $arguments = @('--offline') + $arguments }
        Run-Checked $gradle $arguments
        $apk = Join-Path $root 'app\build\outputs\apk\debug\app-debug.apk'
        if (-not (Test-Path $apk)) { throw 'Gradle returned without producing an APK.' }
        Run-Checked $signer @('verify','--verbose',$apk)
        $out = Join-Path $root 'output'
        New-Item -ItemType Directory -Force -Path $out | Out-Null
        $dest = Join-Path $out 'ImplantMaster-v2.3.0-debug.apk'
        Copy-Item -LiteralPath $apk -Destination $dest -Force
        $sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $dest).Hash.ToLowerInvariant()
        Set-Content -LiteralPath "$dest.sha256" -Encoding ASCII -Value "$sha  ImplantMaster-v2.3.0-debug.apk"
        Write-Host "APK: $dest" -ForegroundColor Green
        Write-Host "SHA256: $sha"
        Write-Host 'Debug signature verified. This is not a Play Store release or proof of clinical validation.'
        $ok = $true
    } finally { Pop-Location }
} catch {
    Write-Host "BUILD BLOCKED: $($_.Exception.Message)" -ForegroundColor Red
} finally {
    if ($started) { Stop-Transcript | Out-Null }
    Write-Host "Log: $log"
}
if ($ok) { exit 0 } else { exit 1 }
