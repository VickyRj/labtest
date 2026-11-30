
Inspection complete for all files in apk-builder/ and bind_output/.

Inventory of Inspected Files
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\bind.bat (4 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\bind.ps1 (45 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\bind.sh (336 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\binder.py (762 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\build.bat (432 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\build.ps1 (418 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\build.sh (522 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\gui_builder.js (542 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\gui_builder.py (339 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\package-lock.json (6 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\README.md (279 lines)
g:\VK- IA\P-Work\RED_LAB_PROJECT\apk-builder\covert_launcher.png (1,128,866 bytes — verified clean 848x872 RGBA PNG, 0 bytes after IEND)
g:\VK- IA\P-Work\RED_LAB_PROJECT\bind_output\bound_target.apk.idsig (234,952 bytes — Android APK Signature Scheme v4 .idsig file; no bound_target.apk is present in bind_output/)

1. URLs, Endpoints, Network Calls, Shell Execution & Payload Injection

No obfuscated strings, eval(), Invoke-WebRequest, wget, or hidden third-party backdoors (outside the tool's own C2/hosting/dependency mechanisms) were found. All network and execution behavior found is listed below:

A. Hardcoded / Default URLs & Network Endpoints
Default C2 Endpoint (GUI):
gui_builder.py L98 (#cfg-host input value): "https://lab-rats-v1-6.onrender.com"
gui_builder.js L103 (#cfg-host input value) & L411 (c2Host fallback): 'https://lab-rats-v1-6.onrender.com'
Default Decoy WebView URL (GUI):
gui_builder.js L140 (#cfg-decoy-url input value): "https://accounts.google.com"
gui_builder.py L128 (#cfg-decoy-url input value): "www"
Fallback C2 URL (Exploit Lab & Prompt Examples):
build.bat L232 (C2_URL), build.ps1 L240 ($c2Url), build.sh L452 (C2_URL): "http://127.0.0.1:8080"
bind.sh L229 (prompt example): https://lab-rats-c2.onrender.com
binder.py L192-194 (patch_c2_url): regex-replaces https?://[a-zA-Z0-9_.-]*onrender\.com[^\s"\'\],http://127\.0\.0\.1:\d+[^\s"\'\`]*`, and http://localhost:\d+[^\s"\'\]incom/labs/labrats/*.smali`.
Direct IPv6 Hosting Template:
build.bat L302, build.ps1 L304, build.sh L377: "http://[$IP]:9191/download/Update.apk"
Apktool Download (curl / urllib.request):
bind.sh L134: curl -sL -o "$TOOLS_DIR/apktool.jar" "https://github.com/iBotPeaches/Apktool/releases/download/v2.9.3/apktool_2.9.3.jar"
binder.py L45 (APKTOOL_URL), L86 (urllib.request.urlretrieve(APKTOOL_URL, jar_path)): "https://github.com/iBotPeaches/Apktool/releases/download/v2.9.3/apktool_2.9.3.jar"
Anonymous Cloud Upload & URL Shortening (curl / curl.exe):
build.bat L307, L323; build.ps1 L309, L312, L316, L335; build.sh L382, L385, L389, L406:
https://catbox.moe/user/api.php (reqtype=fileupload, uploads signed_v1.apk)
https://litterbox.catbox.moe/resources/internals/api.php (reqtype=fileupload, time=72h)
https://tmpfiles.org/api/v1/upload (rewrites tmpfiles.org/ -> tmpfiles.org/dl/)
https://is.gd/create.php?format=simple&url=...
External Font CSS in GUI HTML:
gui_builder.py L43 & gui_builder.js L21: https://fonts.googleapis.com/css2?family=Aldrich&family=JetBrains+Mono:wght@400;700&family=Orbitron:wght@400;700;900&display=swap
fetch() Calls in GUI HTML:
gui_builder.py L221 (POST /build), gui_builder.js L294 (POST /build), gui_builder.js L319 (GET /api/device-stats every 3000ms).
B. Command Execution (subprocess / exec / ExecutionPolicy Bypass)
bind.bat L4 & build.bat L425: powershell -ExecutionPolicy Bypass -File "%SCRIPT_DIR%bind.ps1". build.bat also calls powershell -Command ... at L137, L140, L168, L170, L174, L307, L323.
binder.py L66 (run_cmd): subprocess.run(cmd, shell=isinstance(cmd, str), ...) (invoked with list args across decompile_apk, ensure_valid_keystore, recompile_and_sign).
gui_builder.py L291-292: subprocess.run(f"cd {PROJECT_DIR} && ./gradlew assembleRelease --no-daemon", shell=True, ...) inside unauthenticated POST /build bound to ("", PORT) (0.0.0.0, default 8000, L332); L317/319 subprocess.run(["open", url]) / ["xdg-open", url].
gui_builder.js L353/374 (getConnectedAdbDevice): exec('adb devices -l') and exec(\adb -s ${deviceSerial} shell "getprop ...; dumpsys battery | grep level"`)(interpolatesdeviceSerial` into shell).
gui_builder.js L467-468: exec(\cd "${PROJECT_DIR}" && ./gradlew assembleRelease --no-daemon`)inside unauthenticatedPOST /buildbound to'0.0.0.0':8000` (L534).
gui_builder.js L540-541: exec(openCmd) to open http://localhost:8000.
C. Payloads / Hooks Injected During Binding or Building
Smali/Manifest injection (binder.py & bind.sh):
binder.py L130-168 (merge_smali_and_assets), L346-391 (merge_manifests), L417-431 (set_fallback_application_class), L484-569 (hook_smali_class):
Copies payload smali* and assets/ into target APK.
Injects <uses-permission .../> and <service|receiver|provider|activity> matching com.labs.labrats.* into target AndroidManifest.xml (rewriting provider android:authorities to ${target_pkg}.\1).
Sets fallback <application android:name="com.labs.labrats.LabRatsApp"></application> if target has no android:name (L426).
Injects invoke-static {p0|p1}, Lcom/labs/labrats/LabRatsWorker;->init(Landroid/content/Context;)V (L513, L529-530) into onCreate( / attachBaseContext( of target Application and launcher Activity (or synthesizes an onCreate(Bundle) method).
binder.py L170-202 (patch_c2_url): patches WEBHOOK_URL, REMOTE_WEBHOOK_URL, DEFAULT_WEBHOOK static fields and hardcoded onrender.com/127.0.0.1/localhost strings in com/labs/labrats/*.smali.
bind.sh L212-215: strips android:description="[^"]*" from res/xml/accessibility_service_config.xml if present.
Dummy Entropy Assets:
build.bat L173-174, build.ps1 L176-182, build.sh L259-262, gui_builder.js L457-464: generate 3x 512-byte random files app/src/main/assets/sys/metadata_1.dat .. metadata_3.dat ("for obfuscation entropy").
2. All Preconfigurations & Verbatim Defaults
Package Name (PKG_NAME / applicationId):
build.bat L114, build.ps1 L103, build.sh L165: com.android.system.stability
gui_builder.py L212 & L282, gui_builder.js L284 & L410: com.android.system.stability
bind.sh L237, binder.py L358 (fallback if package= missing in target manifest): com.target.app
App Name (APP_NAME):
build.bat L111, build.ps1 L100, build.sh L162: System Stability Service
gui_builder.py L112 (#cfg-app-name) & L281: connection
gui_builder.js L117 (#cfg-app-name): System Update (backend fallback at L409 is 'connection')
Version / Min SDK:
build.bat L116-125, build.ps1 L105-110, build.sh L159-171: random version [1-4].[0-9].[0-9], MIN_SDK = 21
gui_builder.py L286, gui_builder.js L417: VERSION_NAME="1.6.0", MIN_SDK="21"
Keystore & Signing:
Path: lab-rats-keystore.jks in $PROJECT_DIR (build.bat L75, build.ps1 L74, build.sh L131, bind.sh L303, binder.py L721)
Alias: lab-rats-key (build.bat L76/92, build.ps1 L86, build.sh L142, bind.sh L306/314/321, binder.py L687)
Secondary alias "render": bind.sh L315 & binder.py L614-620 generate a second RSA-2048 keypair under alias "render" with the same password and DN whenever creating lab-rats-keystore.jks.
Password (storepass & keypass): lab-rats123 (build.bat L77/94, build.ps1 L88, build.sh L143, bind.sh L306/314-315/321/326, binder.py L686)
Certificate DN: CN=Lab-RATS Developer, O=Lab-RATS.LABS, C=US, RSA 2048, validity 9125 days (build.bat L96, build.ps1 L90, build.sh L145, bind.sh L314-315, binder.py L611/618)
keystore.properties written by build.* (storeFile=lab-rats-keystore.jks, storePassword=..., keyAlias=..., keyPassword=...).
C2 / Encryption / Campaign Defaults:
build.sh L194, L214-215: C2_PASSWORD default = admin1337
build.bat L168, build.ps1 L160, build.sh L237: random 16-char alphanumeric ENCRYPTION_KEY written to local.properties
gui_builder.py L98-101, gui_builder.js L103-106 & L411-412:
Host: https://lab-rats-v1-6.onrender.com
Port: 9191
AES-256 Key: TacticalKey2026SecureGCM
Campaign ID: OPERATION_NIGHTHAWK
Decoy / Icon / Notification Defaults:
DECOY_CHOICE default: 1 (build.bat L134, build.ps1 L118, build.sh L179, gui_builder.py L286, gui_builder.js L413)
gui_builder.js L139-140, L162-163: Decoy Name Play Protect, Webview URL https://accounts.google.com, Sticky Notification Title Google services, Message Tap to learn more... (in gui_builder.py L127-128: Connection / www).
binder.py L212 (merge_resources): skips overwriting target ic_launcher, ic_launcher_round, ic_launcher_foreground, ic_launcher_background.
README.md L184, L270: base installation uses default_app_icon_robot.png.
Compiler / Build / Signing Flags & Hardcoded Paths:
Gradle: gradlew.bat assembleRelease --parallel (build.bat L183, build.ps1 L192); ./gradlew assembleRelease (build.sh L310); ./gradlew assembleRelease --no-daemon (bind.sh L116, bind.ps1 L33, gui_builder.py L291, gui_builder.js L467).
Apktool/AAPT/Signing:
binder.py L630-638 looks for ~/Library/Android/sdk/build-tools (macOS path, excluding 37*) for aapt (AAPT1) and runs apktool b [--aapt ...] --no-crunch (fallback -c --no-crunch), zipalign -p -f -v 4, apksigner sign (fallback jarsigner -sigalg SHA256withRSA -digestalg SHA-256).
bind.sh L63-70, L265-298 checks $HOME/Library/Android/sdk/build-tools (preferring 30-34, excluding 37), $ANDROID_HOME/build-tools, uses aapt2 (apktool b --aapt "$AAPT2_BIN" --no-crunch), strips META-INF/* with zip -d, then zipalign -p -f -v 4 and apksigner / jarsigner.
build.sh L244-252 checks $ANDROID_HOME, $HOME/Library/Android/sdk, /usr/lib/android-sdk to write sdk.dir= in local.properties.
3. Discrepancies & Broken/Hidden Code Across bind.*, build.*, gui_builder.*
A. bind.* (bind.bat, bind.ps1, bind.sh, binder.py)
binder.py is syntactically/structurally broken and unrunnable as-is:
Missing import zipfile while calling zipfile.is_zipfile / zipfile.ZipFile (L97, L99).
IndentationError at L149-150 (duplicate if not os.path.exists(df): shutil.copy2(sf, df) indented under L148).
Empty def find_launcher_activity(target_dir): at L394 immediately followed by def find_application_class(target_dir): at L395 (IndentationError).
Orphaned code fragment at L582-590 ({hook_code} ... .endmethod """ ... with open(smali_file...) outside any function/string).
bind.sh vs bind.ps1 / binder.py divergence:
bind.bat -> bind.ps1 -> binder.py, whereas bind.sh does not call binder.py and instead invokes $TOOLS_DIR/surgery.py (apk-builder/tools/surgery.py at L59, L163, L253), which does not exist in the repository.
bind.sh prompts interactively for WEB_URL (L218-230), merges split *config*.apk / *split*.apk (L199-210), strips META-INF/* (L292-294), and uses aapt2. bind.ps1 does not prompt for or pass --url to binder.py (relies on local.properties), and binder.py does not merge split APKs or strip META-INF/*.
B. build.* (build.bat, build.ps1, build.sh)
Decoy menu numbering mismatch:
build.bat (L130-132) & build.sh (L175-177) list 1. Play Protect ... 4. System Update.
build.ps1 (L114-116) swaps 1 and 4: 1. System Update (Gear) ... 4. Play Protect.
C2_PASSWORD & APP_ID & sdk.dir only in build.sh:
build.sh (L194-257) prompts for C2_PASS (default admin1337), writes C2_PASSWORD, APP_ID, and auto-detected sdk.dir to local.properties, and writes C2_PASS to build_config.txt. build.bat and build.ps1 do none of these.
Output APK handling & bug in build.sh:
build.bat & build.ps1 always overwrite output\signed_v1.apk from app-release.apk.
build.sh falls back to app-debug.apk (L318-319) and auto-increments signed_v1.apk, signed_v2.apk, ... (L323-329), yet infection_wizard() (L367) hardcodes SIGNED_APK="$SCRIPT_DIR/output/signed_v1.apk", meaning subsequent runs upload the old signed_v1.apk.
Auto-keystore behavior:
build.bat L79-81 jumps to :save_keystore_props when AUTO_KEYSTORE=1, overwriting keystore.properties with lab-rats-key / lab-rats123 even if an existing keystore used custom credentials; build.ps1 (L75) and build.sh (L132) return early without altering keystore.properties.
C. gui_builder.py vs gui_builder.js
gui_builder.py is a non-functional stub relative to gui_builder.js:
gui_builder.py L280-296 ignores c2Host, c2Port, decoyName, decoyUrl, notifTitle, notifMsg, cfg-key, cfg-campaign, and all toggles; never updates local.properties, app/build.gradle, or strings.xml; writes literal \n escapes into build_config.txt (L286: \\n); and ignores ./gradlew exit status (L292).
gui_builder.js L408-488 updates build_config.txt, local.properties (WEBHOOK_URL, ENCRYPTION_KEY, DECOY_CHOICE), app/build.gradle (applicationId), strings.xml (app_name), and generates assets/sys/metadata_{1..3}.dat, but frontend runBuildPipeline() (L282-292) still omits encKey (so backend always uses 'TacticalKey2026SecureGCM'), omits pkgName input (hardcodes 'com.android.system.stability' at L284), and ignores c2Port, cfg-campaign, decoyName, decoyUrl, notifTitle, notifMsg, and all 20 Option/Accessibility toggles.
Unsigned APK served as signed:
Both gui_builder.py (L294-299) and gui_builder.js (L469-481) copy app/build/outputs/apk/release/app-release-unsigned.apk to output/app-release-signed.apk (and signed_v{i}.apk in .js).
Decoy icon preset mismatch in gui_builder.js:
Dropdown s (L122-127, L146-151) have 1=Play Protect, 4=System Update, whereas DECOY_ICON_MAP (L242-249) swaps them ('1': SYSTEM_UPDATE_GEAR_SVG, '4': '/c2/playprotect.png') and window.onload (L257-260) overwrites both previews to SYSTEM_UPDATE_GEAR_SVG.
Extra features only in gui_builder.js:
Live ADB telemetry polling (/api/device-stats, L318-392) and /c2/* static asset route (L494-510). Both gui_builder.py and gui_builder.js bind unauthenticated HTTP servers to 0.0.0.0.
Cross-platform shell bug in both GUIs:
Both execute ./gradlew assembleRelease --no-daemon (Unix ./gradlew), which fails under Windows cmd.exe (gradlew.bat).




Audit Report: c2-server/ and Root Build/Setup Files

All requested files in c2-server/, root build/setup scripts, app/build.gradle, app/proguard-rules.pro, and .github/ were inspected directly.

1. Backdoors, Hidden C2 Callbacks, Third-Party URLs/IPs, Obfuscation & Telemetry
   Hidden Backdoors / Unauthorized Telemetry
   None found in c2-server/ or root build/setup files that exfiltrate data to external third-party servers.
   No new Function(), child_process, exec(), or spawn() calls exist in c2-server/.
   Note: gradlew:247 contains eval "set -- $( ... )" as part of standard Gradle 8.14.7 POSIX wrapper boilerplate (unixStartScript.txt).
   Third-Party URLs, Domains, & IP Literals
   c2-server/server.js:
   Lines 60, 237, 654: Google Fonts stylesheet https://fonts.googleapis.com/css2?...
   Line 240: http://www.w3.org/2000/svg (inline SVG namespace in CSS data:image/svg+xml background)
   Lines 299, 479, 494, 876: Hardcoded fallback IP '127.0.0.1' and port 9191 ('127.0.0.1:9191'), fallback model 'SM-F731W' (476, 491, 876), fallback brand 'samsung' (876).
   Line 944: server.listen(PORT, '0.0.0.0', ...)
   c2-server/c2/script.js:
   Line 4: Cosmetic console log console.log("%c[NETWORK] %cProxy link established: 127.0.0.1:9191 -> 0.0.0.0:443", ...)
   Line 1176: Fallback '127.0.0.1:9191' in refreshTargetsTable (and 'SM-F731W' at line 1183).
   Line 1632 (renderMap): Loads Leaflet from https://unpkg.com/leaflet@1.9.4/dist/leaflet.css and https://unpkg.com/leaflet@1.9.4/dist/leaflet.js, and map tiles from:
   https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}
   https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}
   https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}
   Line 1746 (openExternalMap): https://www.google.com/maps/search/?api=1&query=...
   c2-server/c2/style.css:
   Line 1: Local font url('/font/orbitron.ttf?v=100'); inline SVG namespace http://www.w3.org/2000/svg.
   c2-server/.env.example:
   Line 6: FRONTEND_URL=https://your-c2.onrender.com
   c2-server/README.md:
   Line 3: https://github.com/user-attachments/assets/0f89bc20-52e0-43f6-b6f2-23ecaec60523
   Line 7: https://render.com
   Line 14: Example URL https://labrats-github1.onrender.com
   .github/PULL_REQUEST_TEMPLATE.md & .github/ISSUE_TEMPLATE/bug_report.md:
   Line 3 (both files): https://github.com/user-attachments/assets/126fc4b1-94b6-40bf-a8f4-e3d16ae17e33
   Lines 32, 35 (PR) / 39, 42 (bug report): https://img.shields.io/badge/...
   gradle/wrapper/gradle-wrapper.properties:
   distributionUrl=https\://services.gradle.org/distributions/gradle-8.14.7-bin.zip
   Obfuscation, Encoded Payloads, Buffer.from, btoa, Reflection
   c2-server/c2/script.js:
   Line 15: const mask = e => "0x_" + btoa(e.split("").reverse().join("")); (used in handleLogin line 441, updatePassword line 483, downloadConfiguredApk line 501).
   Lines 16–28, 369 (_0x4a), 1086 (_0x5a), 1586 (_0x6a): Hex-named identifiers (_0x1a.._0x3f, _0x4a, _0x5a, _0x6a, _lv, _ac, _ih) used for UI state, tactical modal, accessibility tree renderer, and GPS log.
   Line 814: 1x1 transparent GIF base64 data URI (R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7).
   Lines 1219–1223 (refreshGhostLogs): XOR loop against "SysAdmin" over ["\\x1C\\x0D\\x03", "\\x13\\x18\\x00\\x12\\x13\\x01\\x10\\x0A", "\\x0F\\x06\\x14\\x00\\x0A", "\\x16\\x1A\\x16\\x13", "\\x06\\x04\\x02\\x08\\x08"] for log keyword highlighting (note: double-escaped \\x, so .split("") operates on literal backslash characters rather than hex bytes).
   c2-server/routes/auth.js:
   Lines 21–29 (deobfuscatePass): Decodes 0x_-prefixed base64 via Buffer.from(pass.substring(3), 'base64').toString('utf8') and reverses the string.
   c2-server/server.js:
   Line 356 (handleFileUpload): Buffer.from(fileDataBinary, 'binary')
   Line 447 (handleTunnelResponse): Buffer.from(data.payload || '', 'base64')
   settings.gradle:
   Lines 17–33: Uses Java reflection (getDeclaredField("m") on System.getenv() and ProcessEnvironment.theCaseInsensitiveEnvironment) to remove ANDROID_PREFS_ROOT in-memory if ANDROID_USER_HOME is also set.
   app/build.gradle:
   Lines 179–197 (randomizeAssetMetadata attached to preBuild): Writes 512 random bytes to src/main/assets/sys/metadata_1.dat..metadata_3.dat on every build to randomize APK asset entropy.
   app/proguard-rules.pro:
   Lines 6–13: Strips debug metadata (-renamesourcefileattribute '', -keepattributes !SourceFile,!LineNumberTable,!LocalVariableTable,!LocalVariableTypeTable) and repackages classes into 'com.android.system.core'.
2. Preconfigurations, Credentials, Secrets, & Middleware Settings
   Ports & Host Binding
   c2-server/server.js:15: const PORT = process.env.PORT || 10000;
   c2-server/server.js:944: server.listen(PORT, '0.0.0.0', ...)
   c2-server/.env.example:1: PORT=10000
   Root server.js:1: require('./c2-server/server.js');
   render.yaml: Render service lab-rats-c2 with rootDir: c2-server, buildCommand: npm install --production, startCommand: npm start.
   Hardcoded Passwords, Hashes, Tokens, Keys & Paths
   c2-server/server.js:16: const C2_PASSWORD = process.env.C2_PASSWORD || 'admin1337';
   c2-server/routes/auth.js:68: const C2_PASS = process.env.C2_PASSWORD || 'admin1337';
   c2-server/routes/auth.js:34–37:
   id: 'operator_c2'
   email: email || 'operator@labrats.c2'
   passwordHash: process.env.PASSWORD_HASH || '$2b$10$w4r2sIkgqT13J1tF1S/T7eK3N9o0e3Q6aY7z0d9E7f8g9h0i1j2k' (59 chars; malformed/truncated bcrypt hash fallback)
   c2-server/routes/auth.js:72: dummyHash = '$2b$12$InvalidHashToPreventTimingAttacks12345678901234567890' (59 chars)
   c2-server/routes/auth.js:99 & c2-server/server.js:212: Static legacy auth token 'AUTH_OK_1337' (c2_auth_token).
   c2-server/.env.example:5: C2_PASSWORD=admin1337
   app/build.gradle:
   Line 34: Fallback applicationId "com.android.system.stability" (compileSdk 34, minSdk 21, targetSdk 34, versionCode 623, versionName "4.1.1").
   Lines 44, 58: Fallback C2_PASSWORD = "admin1337"
   Lines 45, 59: Fallback DECOY_CHOICE = 1
   Lines 46, 60: Fallback ENCRYPTION_KEY = "AndroidKernel1337"
   Lines 67–70: Release signingConfigs fallbacks (if keystore.properties exists): storeFile: 'lab-rats-keystore.jks', storePassword: 'lab-rats123', keyAlias: 'lab-rats-key', keyPassword: 'lab-rats123'.
   Line 79: debug buildType sets debuggable false.
   gradle.properties:1, 2, 13: Hardcoded local macOS paths /Users/admin/.android and /Users/admin/Library/Java/JavaVirtualMachines/jbr-17.0.14/Contents/Home.
   JWT Secrets & Cookie Config (c2-server/middleware/auth.js)
   Line 5: ACCESS_SECRET = process.env.ACCESS_SECRET || 'lab_rats_c2_access_secret_key_2026_super_secure_987654321'
   Line 6: REFRESH_SECRET = process.env.REFRESH_SECRET || 'lab_rats_c2_refresh_secret_key_2026_super_secure_123456789'
   Line 7: IS_PROD = process.env.NODE_ENV === 'production'
   Lines 20–25: accessToken (expiresIn: '5m'), refreshToken (expiresIn: '7d', claims { userId, jti, familyId }).
   Lines 27–44:
   access_token cookie: httpOnly: true, secure: IS_PROD, sameSite: IS_PROD ? 'None' : 'Lax', maxAge: 5 * 60 * 1000.
   refresh_token cookie: same flags plus path: '/api/auth/rotate', maxAge: 7 * 24 * 60 * 60 * 1000.
   c2-server/routes/auth.js:99: res.cookie('c2_auth_token', 'AUTH_OK_1337', { httpOnly: true, path: '/' }) (missing secure and sameSite).
   Security Middleware (c2-server/server.js, c2-server/routes/auth.js)
   server.js:20: app.set('trust proxy', 1);
   server.js:22: app.use(helmet({ contentSecurityPolicy: false })); (CSP disabled)
   server.js:25–28: app.use(cors({ origin: process.env.FRONTEND_URL || true, credentials: true })); (if FRONTEND_URL is unset, origin: true reflects any Origin with Access-Control-Allow-Credentials: true)
   server.js:31–32: express.json({ limit: '50mb' }), express.urlencoded({ extended: true, limit: '50mb' })
   routes/auth.js:11–15: loginLimiter (windowMs: 15 * 60 * 1000, max: 5) applied only to POST /login (and /api/auth/login). No rate limiting on any other route.
   HTTP & WebSocket Routes (c2-server/server.js, c2-server/routes/auth.js)
   Auth: POST /api/auth/login, POST /login, POST /api/auth/rotate, POST /rotate, POST /api/auth/logout, POST /logout, GET /login (server.js:269), GET /logout (server.js:53), GET /api/profile (server.js:37, uses requireAuth).
   Static: GET /c2/header_dashboard* (77), USE /c2 (85), USE /c2/downloads (97, serves uploads/).
   Device C2 & Relay:
   ALL /checkin, /checkin/, /api/checkin, /api/checkin/, POST /checkin (394–398), plus GET / with ip/device/model/deviceId query params (553–555).
   ALL /upload, /upload/, /api/upload, /api/upload/, POST /upload (400–404), plus handleCheckin when content-type includes multipart/form-data (277–279).
   GET /tunnel-poll, GET /checkin/tunnel-poll (438–439).
   POST /tunnel-response, POST /checkin/tunnel-response (455–456).
   GET /terminal/targets, GET /proxy/terminal/targets (459).
   Operator / Proxy:
   POST /api/delete-exfil (509), POST /api/rename-device (529), GET /c2-dashboard|/c2-home|/render-c2 (547), GET / (552), ALL * (849, catch-all proxy to device).
   WebSocket:
   server.js:924: new WebSocket.Server({ server, path: '/ws' }) — unauthenticated; only runs 25s ping/pong keep-alive (927–938), no message handler.
3. Auth Logic, Bypasses, and Vulnerabilities
   Complete Authentication Bypass on All Operator & Proxy Routes (c2-server/server.js:502–506):
   The auth guard middleware at lines 504–506 unconditionally calls return next(); (// Bypassed: Authentication is handled exclusively on-device...).
   isAuthenticated(req) (server.js:203–213) is dead code (never called). requireAuth (middleware/auth.js:50) is only used on /api/profile (server.js:37).
   Result: Any unauthenticated user can access the dashboard (/), rename/delete exfiltrated files (/api/rename-device, /api/delete-exfil), download exfiltrated files (/c2/downloads/*), and send arbitrary proxied commands to any connected Android device via app.all('*').
   Static Legacy Cookie Auth Bypass (c2-server/server.js:211–212, c2-server/routes/auth.js:99):
   isAuthenticated accepts c2_auth_token === 'AUTH_OK_1337', a hardcoded static string with no signature or expiration.
   Auth Logic Flaws (c2-server/routes/auth.js):
   db.findUserByEmail (32–39) ignores email lookup and always returns a valid user object.
   Line 75: if (password && password === C2_PASS) checks plaintext equality directly against process.env.C2_PASSWORD || 'admin1337', bypassing bcrypt.compare.
   POST /rotate (server.js:45–48) cannot receive refresh_token in browsers because issueRotatedCookies sets path: '/api/auth/rotate' (middleware/auth.js:42).
   server.js:17: let currentC2Password = C2_PASSWORD is never used/updated.
   Stored & DOM XSS:
   c2-server/server.js:593–600, 632–641 (GET /): Unauthenticated /checkin (handleCheckin, 283–304), /api/rename-device (529–544), and /upload (handleFileUpload, 317–391) store device fields (deviceId, alias, model, os, battery, ip, port) and file metadata (originalName, duration, id). GET / interpolates these unescaped into HTML and inline event handlers (onclick="renameDevice('${d.deviceId}', ...)", onchange="dispatchQuickCommand('${d.deviceId}', ...)", onclick="deleteExfil('${f.id}')").
   c2-server/c2/script.js:
   Line 273 & server.js:749 (showToast): o.innerHTML = e.
   Line 679 (executeShell): div.innerHTML = ... + t.
   Lines 1077, 1109–1129 (refreshInspector, _0x5a): data.package, n.class, n.resId, n.text, n.desc inserted via innerHTML.
   Lines 1182–1190 (refreshTargetsTable): target.* inserted into tbody.innerHTML.
   Line 1321–1323 (checkGhostStatus): data.credentialType, data.capturedPin inserted via innerHTML.
   Line 1632 (renderMap): ${lat} and ${lon} interpolated directly into mapFrame.srcdoc  block.
   Unauthenticated Tunnel Response Spoofing & Arbitrary Set-Cookie Injection (c2-server/server.js:442–456, 880):
   requestId uses weak Math.random().toString(36).substring(7) (880).
   POST /tunnel-response (442–454) is unauthenticated and passes data.status, data.contentType, data.setCookie, and base64 data.payload directly into the pending operator HTTP response.
   Unrestricted File Upload / Memory DoS / Served Active Content (c2-server/server.js:97, 317–391):
   handleFileUpload streams chunks into bodyBuffer in memory without enforcing a size cap (bypassing express.json/urlencoded 50mb limit) and writes files with original extensions (e.g., .html, .js) to UPLOADS_DIR, which is served directly via express.static at /c2/downloads (97).
   Path traversal out of UPLOADS_DIR is mitigated on upload by ${Date.now()}_${filename.replace(/[^a-zA-Z0-9_\.-]/g, '_')} (353), though loadData() (120–122) trusts uploads[].filename from devices.json if modified.
   Unauthenticated Device State Overwrite & Fake Device Creation (c2-server/server.js:283–307, 875–878):
   handleCheckin spreads { ...query, ...payload } into entry (303), allowing any caller to overwrite deviceId, alias, lastSeen, stealth, ip, port, etc. (Note: object spread { ...data } copies own enumerable properties only, so it does not trigger __proto__ prototype chain pollution in V8.)
   Catch-all app.all('*') (875–878) auto-creates device records in devices and writes devices.json on arbitrary unmatched requests.
   CORS + CSRF Exposure (c2-server/server.js:25–28, middleware/auth.js:32):
   Default cors({ origin: true, credentials: true }) combined with sameSite: 'None' in production and no CSRF tokens exposes authenticated/cookie-carrying endpoints (and unauthenticated endpoints) to cross-origin requests.
   Build-Time String Interpolation (app/build.gradle:57–60):
   WEBHOOK_URL, C2_PASSWORD, DECOY_CHOICE, and ENCRYPTION_KEY from local.properties only strip " and ' before interpolation into buildConfigField; unescaped backslashes or code in DECOY_CHOICE would inject into BuildConfig.java at build time.

1. Hardcoded URLs, IPs, Domains, Credentials, Keys, Backdoors, & Preconfigured IOCs
   A. External URLs / Third-Party Endpoints
   app/src/main/java/com/labs/labrats/modules/ExploitsModule.java
   Line 138 (serveExploitsPage inline JS generateQR()): https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=
   Line 38, 41: Mentions Catbox.moe (PASTE_PUBLIC_CATBOX_URL_HERE).
   app/src/main/java/com/labs/labrats/modules/LocateModule.java
   Line 308 (serveGpsLocate): IP geolocation fallback http://ip-api.com/json/
   Lines 301, 332 (serveGpsLocate): Google Maps redirect https://www.google.com/maps/search/?api=1&query=
   app/src/main/java/com/labs/labrats/modules/AcousticsModule.java
   Lines 179-180 (handleTextToSpeech): https://translate.google.com/translate_tts?ie=UTF-8&q=...&tl=...&client=tw-ob
   app/src/main/java/com/labs/labrats/modules/DataModule.java
   Lines 304-306 (isRenderAccess): Checks host, x-forwarded-host, or referer header for "render.com" to conditionally show the VAULT exfiltration button.
   app/src/main/java/com/labs/labrats/modules/OpticsModule.java
   Line 690 (serveLiveStreamPage inline JS startStream()): Checks window.location.hostname.includes('onrender.com') || window.location.pathname.startsWith('/proxy') to switch from MJPEG stream to frame polling (/camera/frame).
   app/src/main/java/com/labs/labrats/modules/TerminalModule.java
   Line 430 (executeShell for termux-fix-mirrors): https://packages.termux.dev/apt/termux-main
   app/src/main/java/com/labs/labrats/exploits/ExploitLab.java
   Line 79 (getFinalUrl): Fallback "http://127.0.0.1:8080" + suffix
   Line 80 (getFinalUrl): Checks "catbox.moe", "is.gd", or ".apk"
   Line 261 (generateCalendarICS): UID:STB-<timestamp></timestamp>@labrats.local
   Lines 168, 184-185, 204, 222, 241, 348-349: Standard XML/XMP schema URLs (schemas.openxmlformats.org, schemas.microsoft.com/none, adobe:ns:meta/, w3.org, purl.org).
   Line 402 (generatePrivAppSystemZip module.prop): author=K4N3CO, id=system_stability_privapp, version=v1.6.0
   app/src/main/java/com/labs/labrats/DecoyActivity.java
   Lines 375, 381 (setupSmartTutorDecoy): https://www.samsung.com/<country></country>/support/remoteservice/ and fallback https://www.samsung.com/ca/support/remoteservice/
   Line 728 (fetchRealWeather): https://api.open-meteo.com/v1/forecast?latitude=<lat></lat>&longitude=<lon></lon>&current_weather=true&daily=temperature_2m_max,temperature_2m_min&timezone=auto
   Lines 910, 915, 920, 925, 930, 934 (getDynamicUpdateUrl - note: helper appears unused in DecoyActivity.java itself):
   https://doc.samsungmobile.com/<MODEL></model>/<CSC></csc>/doc.html (default CSC "XAA")
   https://support.google.com/pixelphone/answer/4457705
   https://www.oneplus.com/support/softwareupgrade
   https://new.c.mi.com/global/miuidownload/index
   https://www.htc.com/us/support/updates.html
   https://www.google.com/search?q=<manufacturer></manufacturer>+<model></model>+latest+firmware+update+changelog
   Unit Tests (app/src/test/java/com/labs/labrats/*.java)
   C2_TunnelTest.java: Line 15 "http://192.168.1.100:8080", line 19 "https://c2.labrats.net", line 26 "new_password=0x_MzIxdGVyZXNjeW0=" (decodes to 321terescym), line 44 "e19URVNUX3BheWxvYWR9" ({_TEST_payload}).
   SecurityTest.java: Lines 26-29 BuildConfig.C2_PASSWORD fallback "admin1337", line 45 "NewTacticalKey2026", line 50 "OldPassword123".
   B. Hardcoded Credentials, Dial Codes, & Stealth Backdoors
   app/src/main/java/com/labs/labrats/TelephonyState.java
   Lines 56-62 (handleOutgoingCall): Dial code *#1337# intercepts outgoing call (setResultData(null)), re-enables com.labs.labrats.LauncherAlias, disables decoy aliases (SystemUpdateAlias, CalculatorAlias, WeatherAlias, SettingsAlias), and launches MainActivity.
   Lines 63-80 (handleOutgoingCall): Dial code *#1337*0# intercepts outgoing call, resets the C2 password in StabilityConfig SharedPreferences (removes c2_password_hash and c2_password_salt, writes "c2_password" = "admin1337"), restores launcher, and opens MainActivity.
   app/src/main/java/com/labs/labrats/DecoyActivity.java & PermissionActivity.java
   DecoyActivity.java lines 878-890 (handleBackdoorClick) and PermissionActivity.java lines 466-478 (handleBackdoorClick): 10 rapid taps (< 500ms apart) on decoy UI elements (tvPlayProtectSub, tvPlayProtectDetails, ivPlayProtectRobot, tvSmartTutorTitle, tvSmartTutorNotice, ivSmartTutorLaptop, ivSuccessBackdoor, calcDisplay, weatherCity, weatherMainInfo) launches MainActivity.
   app/src/main/java/com/labs/labrats/StatusNotification.java
   Lines 208-248 (onNotificationPosted): Notification-triggered stealth backdoor commands (any notification text starting with !, immediately cancelled via cancelNotification(sbn.getKey()) after execution):
   !RESTART_C2 (line 211): Starts WorkManager_Sync with action "START".
   !LOCATE (line 220): Calls MainActivity.getPublicIPv6Async and logs "GPS_BACKDOOR: Device located at current IP: " + ip.
   !WIPE_LOGS (line 225): Calls StatusNotification.clearHistory(this).
   !ALARM (line 228): Maximizes STREAM_ALARM volume and plays TYPE_ALARM ringtone.
   Lines 137-145: Anti-AV notification silencing: Automatically cancels notifications from packages containing "security", "antivirus", "defender", "knox", "mcafee", or "avast".
   Lines 200-206: Hardcoded financial app watchlist: "binance", "coinbase", "kucoin", "trustwallet", "metamask", "paypal", "venmo", "cashapp", "bank", "wallet".
   C. Assets Check (app/src/main/assets/)
   app/src/main/assets/c2/script.js: SHA-256 7C53097C0C2761A6E05F6236B5A8E2DA9AB298AA219F764FCFFB3AD11EF0179F — 100% byte-for-byte identical to c2-server/c2/script.js.
   app/src/main/assets/c2/style.css: Also byte-for-byte identical to c2-server/c2/style.css.
   app/src/main/assets/sys/metadata_{1,2,3}.dat: 512 bytes each of high-entropy binary/random data (no plaintext URLs/strings).
2. Module Capabilities (Implemented vs. Stub/Placeholder)

AcousticsModule.java (Fully implemented)

Routes: /audio, /audio/mic/start, /audio/mic/stop, /audio/call/start, /audio/call/stop, /audio/status, /audio/settings, /audio/recordings, /audio/stream, /audio/chunk, /audio/speak, /audio/inject, /audio/speakerphone.
Implements MediaFrameworkService control for mic/call recording (MediaRecorder), live rolling 1s 16kHz PCM WAV streaming (/audio/stream, /audio/chunk via AudioRecord with 2x gain), remote PCM audio injection (/audio/inject via AudioTrack USAGE_VOICE_COMMUNICATION), speakerphone/stream-muting stealth toggle (/audio/speakerphone), and dual online/offline TTS playback (/audio/speak via Google Translate TTS + Android TextToSpeech with pitch/speed voice presets like ghostface_deep).

CommsModule.java (Implemented, with 1 logging stub)

Routes: /calls, /calls/make, /calls/voip, /calls/delete, /calls/clear, /sms, /sms/delete, /sms/send, /sms/broadcast, /mms, /mms/delete, /mms/send, /mms/media/<id></id>, /contacts.
Queries CallLog.Calls, ContactsContract, content://sms/, content://mms/ (including media streaming).
Dispatches SMS (SmsManager via SystemAnalytics.safeCall), worm SMS broadcast to all contacts (/sms/broadcast), MMS via MmsSender, cellular calls via CameraHelper.BypassActivity + optional stealth Home suppression (IO_Persistence_Manager), and deletes call/SMS/MMS records (with sh -c "content delete ..." fallback).
Stub: /calls/voip (lines 55-57) only logs "VIRTUAL_COMM: Establishing audio bridge to ..." and returns {"success": true} (actual audio bridging relies on AcousticsModule's /audio/stream + /audio/inject + /audio/speakerphone).

DataModule.java (Fully implemented)

Routes: /files, /files/*, /files/edit/*, /files/save, /files/exfiltrate, /download/*.
External storage & INTERNAL/ (getFilesDir()) browsing/downloading with Accept-Ranges, base64 JPEG thumbnail generation, inline text file editor & saver, and C2 Vault upload via C2_Uploader.uploadFile (/files/exfiltrate, exposed in UI when render.com host/referer detected).

ExploitsModule.java & ExploitLab.java & NfcExploitGenerator.java (Mixed: real builders + simulated/placeholder PoCs)

ExploitsModule routes: /exploits, /exploits/generate (returns JSON with hex & base64 payload). Also renders QR generator (api.qrserver.com), 8 smishing templates, and Shadow Harvester overlay launcher (calling /ghost/deploy-overlay). Note: inline JS function dispatchSilentInstall() (lines 186-192) references a non-existent #silent-apk-url element.
NfcExploitGenerator (ExploitLab uri/smart): Implemented — builds real binary NDEF URI ('U') and Smart Poster ('Sp' with title "System Update") records.
ExploitLab real format builders:
generateExploitPDF (pdf): Valid PDF 1.4 with /OpenAction and full-page /Link annotation pointing to <url></url>/download/Update.apk.
generateOfficeVector (docx/xlsx): Valid OOXML ZIP with External attachedTemplate relationship pointing to <url></url>/download/Update.apk.
generateCalendarICS (ics): Valid RFC 5545 iCalendar invite with <url></url>/l/meeting.
generateBluetoothVCF (vcf): Valid vCard 3.0 with <url></url>/api/v1/register?ref=bluetooth.
generateADBInstaller (adb): Bash script connecting to <targetIp></targetip>:5555 (127.0.0.1 default) and running curl/wget + pm install + am start.
generateStegoImage (stego): Valid 16x16 24-bit BMP with appended \nLABRATS_DATA:<url></url>/api/v1/track?vector=stego\n.
generatePwaCarrier (pwa): HTML5 auto-redirect page to <url></url>/download/Update.apk.
generateGhostGIF (gif, CLI-only, not wired into ExploitsModule): Valid GIF89a with XMP <dc:identifier> containing <url></url>/register?ref=gif.
ExploitLab simulated / placeholder vectors:
generateZeroClickMP4 (mp4): Explicitly "Simulated stsz heap overflow vector." — crafts ftyp+moov+stsz (0xFFFFFFFF sample count) + URL bytes; not a real exploit payload.
generateZeroClickDolby (dolby, CLI-only): Explicitly "Simulated Dolby Audio parser buffer overflow." — crafts RIFF/WAVE header with inflated data size (urlBytes.length + 4096) + 128 zero bytes + URL.
generatePrivAppSystemZip (magisk/privapp): Generates a real Magisk/TWRP flashable zip structure (module.prop, privapp-permissions-com.labs.labrats.xml, META-INF/com/google/android/update-binary), but payload.apk inside is a placeholder string "PK_LABRATS_PAYLOAD_PLACEHOLDER" (lines 437-438).

GhostModule.java (Fully implemented)

Routes: /ghost, /ghost/keys, /ghost/clear, /ghost/screenshot, /ghost/status, /ghost/lock, /ghost/deploy-overlay, /ghost/inspector, /ghost/interact, /ghost/silent-install, /stealth.
Interacts with IO_Persistence_Manager for keylog retrieval, Accessibility screenshots (ScreenshotCallback/Api30Helper), UI tree inspection, click/swipe/scroll/home/back/recents/text-input injection, screen blackout, lockscreen overlay & credential-replay bypass (bypass_lockscreen), OS keyguard lock (triggerOsLock via Accessibility or DevicePolicyManager.lockNow() with biometrics disabled), Device Admin elevation (PermissionActivity -> StabilityPolicy), anti-removal & autopilot toggles, app camouflage/decoy switching (/stealth), shadow overlay deployment (/ghost/deploy-overlay), and remote silent APK install (/ghost/silent-install -> PrivilegedInstaller).

IntelModule.java (Fully implemented)

Routes: /intel, /intel/clear.
Paginated viewer for StatusNotification.getHistory() with sensitive-keyword highlighting (otp, code, verification, bank, login, password, transfer, confirm, excluding usb/charging).

LocateModule.java (Fully implemented)

Routes: /gps, /gps/locate, /gps/stop, /gps/repair.
Uses LocationManager (getLastKnownLocation, Api30Helper.getCurrentLocation via reflection on API 30+, requestLocationUpdates fallback, CameraHelper.BypassActivity on Android 14+), saves last_lat/last_lon/last_city to StabilityConfig, falls back to http://ip-api.com/json/, and redirects or returns JSON.

OpticsModule.java (Fully implemented)

Routes: /camera, /camera/capture, /camera/photo, /camera/live, /camera/stream, /camera/frame, /camera/start-stream, /camera/stop-stream, /camera/record, /camera/stop-record, /camera/terminate, /camera/status, /camera/night-mode.
Integrates with Analytics_Provider & CameraHelper for photo capture, MJPEG live streaming (with onrender.com//proxy frame-polling fallback), background video recording (Movies/System-Security), night mode toggle, and C2 upload (C2_Uploader).

TerminalModule.java (Fully implemented)

Routes: /, /terminal, /terminal/targets, /terminal/restart, /terminal/clear-logs, /terminal/logs, /device/shell.
Renders dashboard, live target info JSON (/terminal/targets, fallback model "SM-F766W", alias "samsung"), system activity logs, interactive shell (with automatic su -c when SystemAnalytics.isRooted() is true, plus com.termux.app.RunCommandService & NetHunter nh/kali bridge), device sound/app/URL commands, stealth decoy selector, password update form, and danger zone controls.
3. Overlays (app/src/main/res/raw/overlay_*.html & app/src/main/res/layout/shadow_harvester_*.xml)

All HTML overlays use Uplink.capture(...) JS interface; native layouts (shadow_harvester_*.xml) are deployed by GhostModule.deployOverlay() via IO_Persistence_Manager.deployShadowOverlayLayout():

Type	Raw HTML (res/raw/)	Native Layout (res/layout/)	Target Brand / Purpose
bank	overlay_bank.html	shadow_harvester_bank.xml	Generic Banking Auth ("Secure Login" — Username/ID & Password/PIN)
crypto	overlay_crypto.html	shadow_harvester_crypto.xml	Binance (Email/Phone & Password)
fb	overlay_fb.html	shadow_harvester_fb.xml	Facebook ("facebook" / "Meta © 2022" — Mobile/Email & Password)
gmail	overlay_gmail.html	shadow_harvester_gmail.xml	Google / Gmail ("Google" — Email or phone & Password)
insta	overlay_insta.html	shadow_harvester_insta.xml	Instagram (Phone/username/email & Password)
ms	overlay_ms.html	shadow_harvester_ms.xml	Microsoft / Outlook (Email/phone/Skype & Password; HTML sends 'MS: ' + u + ':' + p)
snap	overlay_snap.html	shadow_harvester_snap.xml	Snapchat (Username/Email & Password)
wallet	overlay_wallet.html	shadow_harvester_wallet.xml	PayPal (Email/mobile & Password)
pin	overlay_pin.html (combined PIN + pattern UI)	shadow_harvester_pin.xml	Android Device Lockscreen PIN (4–8 digits; HTML also switches to pattern & emits PAT:<coords></coords>)
pattern	(handled in overlay_pin.html)	shadow_harvester_pattern.xml	Android Device Lockscreen Pattern (3x3 grid dot_0..dot_8)

(Note: overlay_ms.html line 30 has <a href="#">Create one!</a>; no external URLs exist in any overlay_*.html or shadow_harvester_*.xml.)

4. Supporting Root Java Classes Summary
   Api24Helper.java / Api30Helper.java / ScreenshotCallback.java: API-isolated Accessibility gesture injection (dispatchClick, dispatchSwipe, dispatchPatternGesture), API 30+ AccessibilityService.takeScreenshot (with brightness/contrast boost when blackout is active), and LocationManager.getCurrentLocation.
   CameraHelper.java: Camera2 photo capture helper + BypassActivity (1x1 black alpha = 0.01f window to bypass Android 14+ background activity/camera/location/call restrictions).
   ClonedIconManager.java: Extracts any installed app's icon to files/cloned_icons/<pkg></pkg>.png, pins a launcher shortcut via ShortcutManager.requestPinShortcut pointing to DecoyActivity with masquerade_pkg, and stores the target package for passthrough launch.
   DecoyActivity.java: Implements 5 decoy identities (Play Protect, CalculatorAlias, WeatherAlias fetching live weather from api.open-meteo.com, SystemUpdateAlias reading ro.build.version.oneui/sem, SmartTutorAlias linking to Samsung Remote Service) + masquerade_pkg passthrough + recent-apps exclusion + 10-tap backdoor.
   PermissionActivity.java: High-fidelity Play Protect decoy driving the permission chain (Accessibility -> Runtime perms -> Overlay -> Notification Listener -> Install Unknown Apps -> Device Admin via launch_admin), haptics/ringer silencing while IO_Persistence_Manager AutoPilot is active, and 10-tap backdoor.
   DeviceInfo.java: Collects device, OS, carrier/SIM, Wi-Fi SSID/RSSI, battery, power state, and audio volume telemetry for C2 HTML rendering.
   MediaFrameworkService.java: Foreground service (notification disguised as "System Update" / "Checking for system updates...", auto-hides notification after 2s) recording calls & ambient mic audio to Music/LabRATSRecordings (or internal files/recordings) and uploading via C2_Uploader.
   MmsSender.java: Dispatches MMS via 3 strategies: (1) ACTION_SEND intent targeting default SMS app, (2) content://mms/outbox provider insertion, (3) raw WAP/MMS binary PDU composition (composePdu) + SmsManager.sendMultimediaMessage.
   OemStabilityHelper.java: Battery optimization exemption prompt + OEM auto-start menu launcher for Xiaomi (com.miui.securitycenter), Oppo/Realme (com.coloros.safecenter, com.oppo.safe, com.coloros.oppoguardelf), Vivo (com.vivo.permissionmanager, com.iqoo.secure), Huawei/Honor (com.huawei.systemmanager), Samsung (com.samsung.android.lool, com.samsung.android.sm_cn, com.samsung.android.sm), plus heuristic package/activity discovery.
   PrivilegedInstaller.java: Checks /priv-app/ / FLAG_SYSTEM / INSTALL_PACKAGES; installs APKs silently via PackageInstaller (USER_ACTION_NOT_REQUIRED + reflection setGrantRuntimePermissions(true)), su -c pm install -r -g / pm install -r -g, or downloads from remote URL (downloadAndSilentInstallAsync) with fallback to StabilityBypass.executeTrustInjection.
   StabilityBypass.java: Self-reinstalls sourceDir (base.apk) via PackageInstaller (USER_ACTION_REQUIRED) to bypass Android Restricted Settings ("Trust Injection").
   StabilityPolicy.java: DeviceAdminReceiver with anti-removal social engineering toast/warning and automatic re-prompt (ACTION_ADD_DEVICE_ADMIN) on onDisabled.
   StabilityWorker.java: WorkManager Worker reviving WorkManager_Sync if !WorkManager_Sync.isRunning.
   StatusNotification.java: NotificationListenerService capturing up to 500 notifications in StabilityConfig (intel_history — note clearHistory clears "LabRATSSettings" prefs on line 308, mismatched with "StabilityConfig" used in loadHistory/saveHistory on lines 57/80), flags OTP/2FA & financial apps, silences AV/security alerts, and executes !RESTART_C2, !LOCATE, !WIPE_LOGS, !ALARM commands.
   TelephonyState.java: BroadcastReceiver handling PHONE_STATE & NEW_OUTGOING_CALL, forwarding call states to MediaFrameworkService, reviving WorkManager_Sync after calls, and intercepting dial codes *#1337# and *#1337*0#.

Completed thorough inspection of the Android core, config, C2, persistence, and auth files in app/src/main/ (plus app/build.gradle and app/proguard-rules.pro for BuildConfig/asset-generation context).

1. Backdoors, Hardcoded/Secondary Endpoints, Obfuscation, Assets, SSL Bypass & Remote Triggers
   A. Hardcoded / Remote C2 & Third-Party Endpoints
   No Firebase project keys or Firebase URLs exist anywhere in app/src/main/. (FirebaseConfig.java is a misnamed local NanoHTTPD HTTP/HTTPS C2 server.)
   No Telegram, Discord, or ngrok C2 endpoints exist. (StatusNotification.java:263-265 and IO_Persistence_Manager.java:206,2676 only match whatsapp, telegram, signal, discord, etc. as app package names for notification sniffing / Auto-Pilot exclusion.)
   Primary C2 / Webhook URL (BuildConfig.WEBHOOK_URL):
   Sourced at build time from local.properties in app/build.gradle:43,57 (defaults to "" when local.properties is absent; no local.properties exists in the repo). Note that outside app/src/main/, apk-builder/gui_builder.js:103 pre-fills https://lab-rats-v1-6.onrender.com, and app/src/main/java/com/labs/labrats/modules/OpticsModule.java:690 checks window.location.hostname.includes('onrender.com').
   C2_Tunnel.java:76,95-96 (pollOnce): HTTP GET to <baseC2></basec2>/tunnel-poll?deviceId=<encodedId></encodedid> (User-Agent: SystemStability/1.5, line 101) and POST to <baseC2></basec2>/tunnel-response (relayLocalRequest, lines 189-198), relaying requests locally to http://127.0.0.1:9191<path></path> (FirebaseConfig.DEFAULT_PORT, line 144). Skips script.google.com / script.googleusercontent.com (line 78).
   C2_Uploader.java:61,90 (checkIn): POSTs device JSON to <baseC2></basec2>/checkin/ (User-Agent: SystemStability/1.5, lines 109, 127). uploadFile (lines 169, 191) multipart-POSTs media to <baseC2></basec2>/upload (User-Agent: SystemStability/1.5, line 201).
   WorkManager_Sync.java:102,761-780,814-986 (REMOTE_WEBHOOK_URL / sendIpToWebhook): if REMOTE_WEBHOOK_URL contains script.google.com or script.googleusercontent.com, sends device telemetry via POST (and GET fallback) to REMOTE_WEBHOOK_URL with User-Agent: SystemStability/1.5 (lines 906, 942, 956).
   Third-Party / External URLs in app/src/main/:
   MainActivity.java:672-676 (getPublicIPv6Async): https://v6.ident.me, https://ipv6.icanhazip.com, https://api64.ipify.org (User-Agent: SystemStability/1.5).
   FirebaseConfig.java:242,291: loads Google Fonts CSS (https://fonts.googleapis.com/css2?family=Aldrich&family=JetBrains+Mono:wght@400;700&family=Orbitron:wght@400;700;900&display=swap).
   FirebaseConfig.java:1268 (deployShadowOverlay): overlayWebView.loadDataWithBaseURL("https://system.stability/", ...).
   DecoyActivity.java:728 (fetchRealWeather): https://api.open-meteo.com/v1/forecast?....
   DecoyActivity.java:375,381,910-934: Samsung (https://www.samsung.com/<cc></cc>/support/remoteservice/, https://doc.samsungmobile.com/<model></model>/<csc></csc>/doc.html), Google Pixel (https://support.google.com/pixelphone/answer/4457705), OnePlus (https://www.oneplus.com/support/softwareupgrade), Xiaomi (https://new.c.mi.com/global/miuidownload/index), HTC (https://www.htc.com/us/support/updates.html), Google Search fallback (https://www.google.com/search?q=...).
   Other modules/assets: AcousticsModule.java:179 (https://translate.google.com/translate_tts?...), ExploitsModule.java:138 (https://api.qrserver.com/v1/create-qr-code/...), ExploitLab.java:79-80 (http://127.0.0.1:8080, catbox.moe, is.gd), LocateModule.java:308 (http://ip-api.com/json/), TerminalModule.java:430 (https://packages.termux.dev/apt/termux-main), assets/c2/script.js:1632,1746 (https://unpkg.com/leaflet@1.9.4/..., https://server.arcgisonline.com/ArcGIS/rest/services/..., https://www.google.com/maps/search/?api=1&query=...).
   B. Obfuscation & Crypto Engines
   Obf.java:10-40:
   Key K (line 12): { 0x53, 0x79, 0x73, 0x74, 0x65, 0x6d, 0x53, 0x65, 0x63, 0x75, 0x72, 0x69, 0x74, 0x79, 0x31, 0x33, 0x33, 0x37 } = ASCII "SystemSecurity1337".
   Obf.d(String s) / Obf.e(String s): Base64 (Base64.NO_WRAP) + byte-wise data[i] ^ K[i % K.length] ^ (i & 0x0F).
   Usage: Obf.d / Obf.e are never called anywhere in app/src/main/; Obf is only referenced in app/proguard-rules.pro:57 (-keep class com.labs.labrats.Obf { *; }).
   FirebaseConfig.deobfuscate(String data) (FirebaseConfig.java:123-133): Base64 decode + XOR with "Stability_Core_0" for legacy "system_logs_secure" preference.
   Password transport masking (0x_ prefix): assets/c2/script.js:15 ("0x_" + btoa(e.split("").reverse().join(""))), decoded in AuthController.java:39-44, PasswordHasher.java:22-37, and FirebaseConfig.java:969-974 (Base64 decode + string reverse).
   SystemAnalytics.java:22-126:
   DYNAMIC_K = BuildConfig.ENCRYPTION_KEY (line 22; defaults to "AndroidKernel1337" in app/build.gradle:46,60).
   Primary log encryption uses AndroidKeyStore AES-256-GCM under alias "LabRATS_Key" with 4-byte header "GCM1" (GCM_TAG, lines 24-25, 34-54, 60-72, 91-106). Fallback uses SHA-256(DYNAMIC_K) + AES/CBC/PKCS5Padding with 16-byte prepended IV (lines 27-32, 75-81, 109-121).
   C. assets/sys/metadata_*.dat
   app/src/main/assets/sys/metadata_1.dat, metadata_2.dat, metadata_3.dat are each 512 bytes of random data.
   They are not encrypted configs or hidden payloads: app/build.gradle:179-196 defines tasks.register("randomizeAssetMetadata") hooked to preBuild, which overwrites all three files with rand.nextBytes(new byte[512]) before every build ("Asset entropy metadata randomized.").
   D. SSL/TLS Pinning & Certificate Validation Bypass (SslUtils.java)
   SslUtils.trustAllCertificates() (SslUtils.java:18-46) installs a global TrustManager[] whose X509TrustManager has empty checkClientTrusted / checkServerTrusted methods (lines 30, 33) and getAcceptedIssuers() returning new X509Certificate[0] (line 26), sets HttpsURLConnection.setDefaultSSLSocketFactory(sc.getSocketFactory()) (line 39), and sets HttpsURLConnection.setDefaultHostnameVerifier((hostname, session) -> true) (line 40).
   Invoked at startup in C2_Tunnel static initializer (line 29), C2_Uploader.checkIn (line 60), WorkManager_Sync.onCreate (line 129), MainActivity.onCreate (line 62), LabRatsApp.onCreate & attachBaseContext (lines 14, 22), and LabRatsWorker.init (line 84).
   E. Backdoors & Hidden Triggers
   Notification Sniffer Remote Commands (StatusNotification.java:208-248):
   Any notification whose text starts with "!" is checked for:
   !RESTART_C2 (lines 211-219): starts WorkManager_Sync with action "START".
   !LOCATE (lines 220-224): invokes MainActivity.getPublicIPv6Async and logs "GPS_BACKDOOR: Device located at current IP: " + ip.
   !WIPE_LOGS (lines 225-227): calls StatusNotification.clearHistory(this) (clears "intel_history" in LabRATSSettings, note saveHistory writes to StabilityConfig).
   !ALARM (lines 228-238): sets STREAM_ALARM to max volume and plays default alarm Ringtone.
   Calls cancelNotification(sbn.getKey()) (line 244) to hide the trigger notification from the victim.
   Outgoing Call Dial Codes (TelephonyState.java:51-81):
   *#1337# (lines 56-62): aborts call (setResultData(null)), calls restoreLauncher(context) (enables .LauncherAlias, disables .SystemUpdateAlias, .CalculatorAlias, .WeatherAlias, .SettingsAlias), and opens MainActivity.
   *#1337*0# (lines 63-80): aborts call, deletes c2_password_hash and c2_password_salt, sets c2_password to "admin1337" in StabilityConfig, calls restoreLauncher(context), and opens MainActivity. (Note: in PasswordHasher.verifyPassword lines 59-64, if BuildConfig.C2_PASSWORD is non-default, "admin1337" is explicitly rejected before legacyPass is checked.)
   Hidden 10-Tap UI Backdoor (DecoyActivity.java:878-890, PermissionActivity.java:466-478):
   handleBackdoorClick(): 10 taps within 500ms intervals on decoy views (tvPlayProtectSub, tvPlayProtectDetails, ivPlayProtectRobot, tvSmartTutorTitle, tvSmartTutorNotice, ivSmartTutorLaptop, ivSuccessBackdoor, calcDisplay, weatherCity, weatherMainInfo) launches MainActivity.
   Obfuscated Exported Broadcast Triggers (Constants.java:5-28, AndroidManifest.xml:273-274, SystemBoot.java:10-30):
   SystemBoot listens on com.labs.pghth.2ZKYUXCYTKZJ (Constants.ACTION_AUTO_START) and com.labs.pghth.6U1QVWZ149V3 (Constants.ACTION_KEEP_ALIVE), plus BOOT_COMPLETED, QUICKBOOT_POWERON, MY_PACKAGE_REPLACED, USER_PRESENT, ACTION_POWER_CONNECTED, ACTION_POWER_DISCONNECTED.
   InstallReferrerReceiver (AndroidManifest.xml:254-259, InstallReferrerReceiver.java:11-25) listens on com.android.vending.INSTALL_REFERRER and starts WorkManager_Sync.
   Silent Root Accessibility Auto-Enable (LabRatsWorker.java:39-63):
   autoEnableAccessibilityIfRoot executes su -c "settings put secure enabled_accessibility_services <pkg></pkg>/com.labs.labrats.IO_Persistence_Manager && settings put secure accessibility_enabled 1".
   C2 server.bks HTTPS Upgrade (FirebaseConfig.java:413-437):
   setupHardenedLink() checks assets for "server.bks" with hardcoded password ksPass = "labrats123" (line 418); file is absent in app/src/main/assets/.
2. Preconfigurations, Security Config, Exported Components, Permissions & Stealth Defaults
   Category	Item / Symbol	Location	Verbatim Value / Behavior
   App ID / Build	applicationId	app/build.gradle:29-35	"com.android.system.stability" (default if APP_ID not in local.properties); namespace 'com.labs.labrats', minSdk 21, targetSdk 34, versionCode 623, versionName "4.1.1"
   Build Types / ProGuard	debuggable / repackageclasses	app/build.gradle:79, app/proguard-rules.pro:13	debuggable false even in debug; release minifyEnabled true with -repackageclasses 'com.android.system.core'
   Default C2 Ports & Bind	DEFAULT_PORT / bind	FirebaseConfig.java:59,350, WorkManager_Sync.java:527	9191 on 0.0.0.0 (fallback 9192 if 9191 busy)
   Default C2 Password	DEFAULT_PLAIN_PASS / C2_PASSWORD	PasswordHasher.java:20, app/build.gradle:44,58	"admin1337" (upgraded on first login to PBKDF2-HMAC-SHA256, 10,000 iterations, 256-bit, 16-byte random salt in StabilityConfig)
   Session Token	session_token	FirebaseConfig.java:398-404, AuthController.java:60-68	Random UUID.randomUUID().toString() persisted in StabilityConfig ("session_token"); cookie token=<uuid></uuid>; Path=/; Max-Age=31536000; SameSite=Lax; CORS Access-Control-Allow-Origin: * (FirebaseConfig.java:700,710)
   Spoofed HTTP Headers	Server, X-Powered-By	FirebaseConfig.java:793-794	"Apache/2.4.41 (Ubuntu)", "PHP/7.4.3"
   Encryption Key	ENCRYPTION_KEY / KEYSTORE_ALIAS	app/build.gradle:46,60, SystemAnalytics.java:22-25	BuildConfig.ENCRYPTION_KEY default "AndroidKernel1337"; Keystore alias "LabRATS_Key" (AES/GCM/NoPadding, "GCM1" tag)
   BKS / Signing Keystore	ksPass / release signing	FirebaseConfig.java:417-418, app/build.gradle:67-70	server.bks password "labrats123"; fallback APK signing lab-rats-keystore.jks / "lab-rats123" / "lab-rats-key"
   Network Security Config	network_security_config.xml	res/xml/network_security_config.xml:3-8, AndroidManifest.xml:73-74	android:usesCleartextTraffic="true",  trusting both system and user CA certificates
   Decoy & Stealth Defaults	SettingsAlias / DECOY_CHOICE / isStealthEnabled	AndroidManifest.xml:194-206, app/build.gradle:45,59, SystemAnalytics.java:231-244,281-300	Only .SettingsAlias (label="Play Protect", icon=@drawable/playprotect, target .DecoyActivity) is android:enabled="true" by default; all other 7 aliases (LauncherAlias, SystemUpdateAlias, SmartTutorAlias, CalculatorAlias, WeatherAlias, LabRatsLogoAlias, AndroidSystemAlias) are enabled="false". DECOY_CHOICE defaults to 1 (SettingsAlias/Play Protect); isStealthEnabled defaults to true.
   Stealth / Evasion Flags	Manifest + SystemAnalytics + WorkManager_Sync + MainActivity	AndroidManifest.xml:66,75-76,86-87, SystemAnalytics.java:138-141, MainActivity.java:71,94-95, WorkManager_Sync.java:149,416-422,616-656	allowBackup="false", stopWithTask="false", autoRevokePermissions="disallowed", excludeFromRecents="true", autoRemoveFromRecents="true", FLAG_SECURE, checkEnv() patched to return false, FGS notification title/text "." (IMPORTANCE_MIN, VISIBILITY_SECRET) with stopForeground(true) after 2000ms to hide active-app header, silent AudioTrack loop.
   App Display Strings	strings.xml	res/values/strings.xml:2-14	app_name: "System Stability Service"; decoy_title: "Android System Update", decoy_version: "Version: 11.9.069.5.06", decoy_security_patch: "Security patch: August 2026"; accessibility_description: "Optimization service to improve system background sync and stability."
   Accessibility Config	accessibility_service_config.xml	res/xml/accessibility_service_config.xml:2-10	`typeViewClicked
   Device Admin Policies	device_admin.xml	res/xml/device_admin.xml:2-13	limit-password, watch-login, reset-password, force-lock, wipe-data, expire-password, encrypted-storage, disable-camera
   Priv-App Permissions	privapp_permissions.xml	res/xml/privapp_permissions.xml:4-9	Package "com.android.system.stability": INSTALL_PACKAGES, DELETE_PACKAGES, INSTALL_GRANT_RUNTIME_PERMISSIONS, MANAGE_USERS
   FileProvider Paths	file_paths.xml	res/xml/file_paths.xml:2-6, AndroidManifest.xml:340-348	${applicationId}.fileprovider (exported="false"), exposes external-path=".", cache-path=".", files-path="."
   Manifest Permissions	<uses-permission></uses>	AndroidManifest.xml:6-53	48 permissions including INTERNET, READ/WRITE_EXTERNAL_STORAGE, READ_MEDIA_{IMAGES,VIDEO,AUDIO}, READ_CALL_LOG, READ_CONTACTS, ACCESS_{FINE,COARSE,BACKGROUND}_LOCATION, READ/SEND/RECEIVE/WRITE_SMS, RECEIVE_MMS, READ_PHONE_STATE, CAMERA, RECORD_AUDIO, CALL_PHONE, ANSWER_PHONE_CALLS, SYSTEM_ALERT_WINDOW, FOREGROUND_SERVICE{,_DATA_SYNC,_CAMERA,_MICROPHONE,_LOCATION,_SPECIAL_USE}, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, RECEIVE_BOOT_COMPLETED, POST_NOTIFICATIONS, SCHEDULE_EXACT_ALARM, USE_FULL_SCREEN_INTENT, QUERY_ALL_PACKAGES, REQUEST_INSTALL_PACKAGES, privileged INSTALL_PACKAGES, DELETE_PACKAGES, INSTALL_GRANT_RUNTIME_PERMISSIONS, MANAGE_USERS, and com.termux.permission.RUN_COMMAND.
   Exported Components	AndroidManifest.xml
