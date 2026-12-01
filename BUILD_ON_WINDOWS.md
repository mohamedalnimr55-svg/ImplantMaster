# Implant Master 2.3.0 — Local Android build kit

The application and clinical assets are unchanged. This build kit is an alternative to GitHub Actions and does not upload anything.

1. Extract the ZIP on Windows 10/11. Have Java 17 or 21 installed (Android Studio's bundled JBR is also supported), internet access, and enough disk space for SDK/Gradle dependencies (several GB recommended).
2. Review `tools/Build-Windows.ps1` if desired, then double-click `BUILD_APK.cmd`. The launcher uses a process-only PowerShell execution-policy override; it does not change your system policy permanently. Review Android SDK licenses when prompted. No purchase is required to build the debug APK.
3. On success, find `output/ImplantMaster-v2.3.0-debug.apk` and its SHA-256 file. A success message is printed only after Gradle and APK signature verification succeed. You may need to permit installation from the file manager on your phone. This debug APK is for personal testing, not a production release.
4. If blocked, retain `build-logs/*.txt`. Do not assume an earlier APK is newly built. For subsequent offline builds (only after dependencies are cached), invoke `powershell -NoProfile -File tools/Build-Windows.ps1 -Offline` in a terminal where local script execution is permitted.

The script checks the SHA-256 of the two pinned bootstrap ZIPs against their official published checksums. SDK package and Gradle dependency downloads require network access and are handled by the respective official tools. A dedicated cache is used under `%LOCALAPPDATA%\ImplantMasterBuild`. No credentials or medical data are required.

Sources: https://developer.android.com/studio/ and https://gradle.org/release-checksums/ (Gradle 8.9). The JDK and SDK license steps require the user's own approval. The script has been reviewed structurally but has not been run on Windows or used to build an APK in the current restricted environment.

Subtitle coverage is unchanged: 1/58 external bilingual draft pairs; ten original offline bilingual simulations. Independent clinical/audio verification remains incomplete. For authorized local media, the existing `tools/transcribe_authorized.py` pipeline is included; its model dependencies are not bundled.
