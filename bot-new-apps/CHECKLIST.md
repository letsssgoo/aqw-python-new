# Build Checklist

- [x] Create Python app backend (config store, script catalog, GitHub updater, session manager, log router, telemetry, resource monitor, HTTP API)
- [x] Create lightweight HTML/CSS/JS frontend matching the Stitch mockups (all 10 screens + desktop variants)
- [x] Implement onboarding, background permissions screen, tabs workspace, telemetry panels, resource sheet, logs
- [x] Implement new-tab wizard (choose player, choose script, review & start)
- [x] Implement profiles list, profile editor (server fetch, classes, whitelist, behaviour, advanced)
- [x] Implement script library with GitHub update, rollback, search, favorites, detail sheet
- [x] Implement settings, export/import, reset, theme, runtime/background controls
- [x] Add desktop launcher script and verify app with real account (login/run/stop/logs + live telemetry)
- [x] Create Android project (WebView shell + Chaquopy Python engine + same UI + native background permission bridge + seeded scripts)
- [x] Build debug APK and verify output (`bot-new-apps/android/dist/AQW-Bot-Console-debug.apk`)
- [x] Build Windows EXE and verify local API/UI/profile creation (`bot-new-apps/desktop/dist/AQW-Bot-Console.exe`)
- [x] Final review against PRD acceptance criteria (mobile 390px and desktop 1440px visual smoke checks, no JS errors)

Remaining optional follow-ups:
- Install debug APK on a physical Android device to verify runtime permissions and WebView behavior.
- Configure a signed release APK/AAB for distribution.
