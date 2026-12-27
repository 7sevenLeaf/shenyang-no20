# 编译并签名「沈阳二十中」安卓横屏离线安装包（APK）。
param(
    [string]$OutApk = ""
)
$ErrorActionPreference = 'Stop'

$AndroidDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoDir = Split-Path -Parent $AndroidDir
$DocsDir = Join-Path $RepoDir 'docs'
$WorkDir = Join-Path $RepoDir 'tmp\android-build'
if (-not $OutApk) {
    $OutApk = Join-Path $WorkDir 'shenyang-no20-android-landscape.apk'
}

$Sdk = if ($env:ANDROID_HOME) { $env:ANDROID_HOME } elseif ($env:ANDROID_SDK_ROOT) { $env:ANDROID_SDK_ROOT } else { Join-Path $env:LOCALAPPDATA 'Android\Sdk' }
$PlatformDir = Get-ChildItem (Join-Path $Sdk 'platforms') -Directory | Sort-Object Name -Descending | Select-Object -First 1
$BuildToolsDir = Get-ChildItem (Join-Path $Sdk 'build-tools') -Directory | Sort-Object Name -Descending | Select-Object -First 1
if (-not $PlatformDir -or -not $BuildToolsDir) {
    throw "未找到 Android SDK platforms 或 build-tools：$Sdk"
}

$AndroidJar = Join-Path $PlatformDir.FullName 'android.jar'
$Aapt2 = Join-Path $BuildToolsDir.FullName 'aapt2.exe'
$D8 = Join-Path $BuildToolsDir.FullName 'd8.bat'
$ZipAlign = Join-Path $BuildToolsDir.FullName 'zipalign.exe'
$ApkSigner = Join-Path $BuildToolsDir.FullName 'apksigner.bat'

$Jbr = 'C:\Program Files\Android\Android Studio\jbr'
$JavaHome = if (Test-Path (Join-Path $Jbr 'bin\javac.exe')) { $Jbr } elseif ($env:JAVA_HOME) { $env:JAVA_HOME } else { Split-Path -Parent (Split-Path -Parent (Get-Command javac).Source) }
$env:JAVA_HOME = $JavaHome
$Javac = Join-Path $JavaHome 'bin\javac.exe'
$Keytool = Join-Path $JavaHome 'bin\keytool.exe'

Write-Host "SDK Platform: $($PlatformDir.Name) | Build-Tools: $($BuildToolsDir.Name) | JDK: $JavaHome"

if (Test-Path $WorkDir) { Remove-Item $WorkDir -Recurse -Force }
$ResCompiled = Join-Path $WorkDir 'res-compiled'
$GenDir = Join-Path $WorkDir 'gen'
$ObjDir = Join-Path $WorkDir 'obj'
$DexDir = Join-Path $WorkDir 'dex'
$AssetsRoot = Join-Path $WorkDir 'assets'
$WwwDir = Join-Path $AssetsRoot 'www'
New-Item -ItemType Directory -Force -Path $ResCompiled, $GenDir, $ObjDir, $DexDir, (Join-Path $WwwDir 'maps'), (Join-Path $WwwDir 'preview') | Out-Null

# 1. 准备离线网页资源（保留全部三维场景、底图、26地点缩略图与横屏开场影片）
$CoreFiles = @('index.html', 'style.css', 'app.js', 'red.svg', 'walk.json', 'campus.gz', 'sun.bin.gz', 'light.bin.gz', '13.webp', 'three-license.txt')
foreach ($f in $CoreFiles) {
    Copy-Item (Join-Path $DocsDir $f) (Join-Path $WwwDir $f)
}
Get-ChildItem (Join-Path $DocsDir 'maps') -File |
    Where-Object { $_.Name -notlike 'arrival-portrait*' -and $_.Name -notlike 'arrival-tablet*' } |
    Copy-Item -Destination (Join-Path $WwwDir 'maps')
Get-ChildItem (Join-Path $DocsDir 'preview') -File |
    Copy-Item -Destination (Join-Path $WwwDir 'preview')

# 2. 编译资源并打包基础 APK（mp4/webp/gz/json 不二次压缩，确保支持分段快进与零拷贝读取）
& $Aapt2 compile --dir (Join-Path $AndroidDir 'res') -o (Join-Path $ResCompiled 'res.zip')
if ($LASTEXITCODE -ne 0) { throw 'aapt2 compile 失败' }

$BaseApk = Join-Path $WorkDir 'base.apk'
& $Aapt2 link `
    -o $BaseApk `
    -I $AndroidJar `
    --manifest (Join-Path $AndroidDir 'AndroidManifest.xml') `
    -A $AssetsRoot `
    -0 mp4 -0 webp -0 gz -0 json `
    --java $GenDir `
    --min-sdk-version 24 `
    --target-sdk-version 35 `
    (Join-Path $ResCompiled 'res.zip')
if ($LASTEXITCODE -ne 0) { throw 'aapt2 link 失败' }

# 3. 编译 Java 源码为 classes.dex
$JavaSources = @(
    Get-ChildItem (Join-Path $AndroidDir 'src') -Recurse -Filter '*.java' | ForEach-Object { $_.FullName }
    Get-ChildItem $GenDir -Recurse -Filter '*.java' | ForEach-Object { $_.FullName }
)
& $Javac --release 11 -encoding UTF-8 -classpath $AndroidJar -d $ObjDir @JavaSources
if ($LASTEXITCODE -ne 0) { throw 'javac 编译失败' }

$ClassFiles = Get-ChildItem $ObjDir -Recurse -Filter '*.class' | ForEach-Object { $_.FullName }
& $D8 --min-api 24 --lib $AndroidJar --output $DexDir @ClassFiles
if ($LASTEXITCODE -ne 0) { throw 'd8 转换失败' }

# 4. 干净地重打包并写入 classes.dex（保证 resources.arsc 与媒体/模型资源不压缩，消除 zipalign 告警）
$UnalignedApk = Join-Path $WorkDir 'unaligned.apk'
python -c "
import zipfile, sys
src, dex, dst = sys.argv[1], sys.argv[2], sys.argv[3]
store_ext = ('.arsc', '.mp4', '.webp', '.gz', '.json')
with zipfile.ZipFile(src, 'r') as zin, zipfile.ZipFile(dst, 'w') as zout:
    for info in zin.infolist():
        data = zin.read(info.filename)
        ct = zipfile.ZIP_STORED if info.filename.endswith(store_ext) else zipfile.ZIP_DEFLATED
        zi = zipfile.ZipInfo(info.filename, date_time=(2026, 1, 1, 0, 0, 0))
        zi.compress_type = ct
        zout.writestr(zi, data, compress_type=ct)
    zi = zipfile.ZipInfo('classes.dex', date_time=(2026, 1, 1, 0, 0, 0))
    zi.compress_type = zipfile.ZIP_DEFLATED
    zout.writestr(zi, open(dex, 'rb').read(), compress_type=zipfile.ZIP_DEFLATED)
" $BaseApk (Join-Path $DexDir 'classes.dex') $UnalignedApk
if ($LASTEXITCODE -ne 0) { throw '打包 classes.dex 失败' }

# 5. 对齐并签名
$AlignedApk = Join-Path $WorkDir 'aligned.apk'
& $ZipAlign -p -f 4 $UnalignedApk $AlignedApk
if ($LASTEXITCODE -ne 0) { throw 'zipalign 失败' }
& $ZipAlign -c -p 4 $AlignedApk
if ($LASTEXITCODE -ne 0) { throw 'zipalign 校验失败' }

$KeystoreDir = Join-Path $env:USERPROFILE '.android'
New-Item -ItemType Directory -Force -Path $KeystoreDir | Out-Null
$Keystore = Join-Path $KeystoreDir 'sy20-campus.keystore'
if (-not (Test-Path $Keystore)) {
    & $Keytool -genkeypair -v -keystore $Keystore -storetype PKCS12 -alias sy20 -keyalg RSA -keysize 2048 -validity 9125 -storepass sy20campus -keypass sy20campus -dname "CN=Shenyang No.20 High School, O=SY20, C=CN"
    if ($LASTEXITCODE -ne 0) { throw '生成签名密钥失败' }
}

$OutParent = Split-Path -Parent $OutApk
if ($OutParent) { New-Item -ItemType Directory -Force -Path $OutParent | Out-Null }
& $ApkSigner sign --ks $Keystore --ks-key-alias sy20 --ks-pass pass:sy20campus --key-pass pass:sy20campus --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true --out $OutApk $AlignedApk
if ($LASTEXITCODE -ne 0) { throw 'apksigner 签名失败' }

& $ApkSigner verify --verbose $OutApk
if ($LASTEXITCODE -ne 0) { throw 'apksigner 校验失败' }

$SizeMB = [math]::Round((Get-Item $OutApk).Length / 1MB, 2)
Write-Host "APK 构建完成: $OutApk ($SizeMB MB)"
