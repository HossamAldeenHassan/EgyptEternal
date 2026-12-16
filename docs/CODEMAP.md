# CODEMAP (EXTRACTED only, generated locally)

## index.html (21451 lines)
- functions: init:371, fr:373, env:374, tone:375, dum:376, tak:377, sched:378, startDrone:383, stopDrone:384, play:385, stop:386, sfx:387, PH:397, esc:398, srclabel:399, fig:400, para:402, show:403, strip:406, prLoad:426, prSave:427, shuf:485, qKey:486, recount:487, quizHTML:488, ans:498, x:501, qNext:510, qAgain:511, afterQuiz:512, IMG:527, kl:588, p:590, kd:593, p:595, hl:597, kq:603, acc:609, MAPget:612, vstop:614, vplay:615, _p:616, par:626, tm:627, getSm:650, memSave:654, modeUI:659, b64blob:663, ctx:664, bub:667, pulse:668, say:669, aiSend:670, usr:689, hp:690, memLoad:691, setU:692, am:693, openW:701, closeW:711
- storage keys EXTRACTED: ee_lang, ee_visited, egyptWorldProgress

## privacy.html (51 lines)
- functions: -
- storage keys EXTRACTED: -

## sw.js (11 lines)
- functions: -
- storage keys EXTRACTED: -

## web/sw.js (11 lines)
- functions: -
- storage keys EXTRACTED: -

## www/index.html (21451 lines)
- functions: init:371, fr:373, env:374, tone:375, dum:376, tak:377, sched:378, startDrone:383, stopDrone:384, play:385, stop:386, sfx:387, PH:397, esc:398, srclabel:399, fig:400, para:402, show:403, strip:406, prLoad:426, prSave:427, shuf:485, qKey:486, recount:487, quizHTML:488, ans:498, x:501, qNext:510, qAgain:511, afterQuiz:512, IMG:527, kl:588, p:590, kd:593, p:595, hl:597, kq:603, acc:609, MAPget:612, vstop:614, vplay:615, _p:616, par:626, tm:627, getSm:650, memSave:654, modeUI:659, b64blob:663, ctx:664, bub:667, pulse:668, say:669, aiSend:670, usr:689, hp:690, memLoad:691, setU:692, am:693, openW:701, closeW:711
- storage keys EXTRACTED: ee_lang, ee_visited, egyptWorldProgress


## Security, Tour & World Enhancements (3.4.6 Pass)
- **Head & CSP**: Replaced `meta[name="claude:search"]` with `meta[name="description"]` and added an offline `<meta http-equiv="Content-Security-Policy">` permitting `'self' data: blob:` + `frame-src 'self' data: blob:` for the 3D `iframe.srcdoc` world.
- **XSS fix**: Escaped `names[0]`, `names[1]`, and `names[turn]` in `family()` inside `#ee34-outer`.
- **Android WebView hardening (`MainActivity.java`)**: Added `shouldOverrideUrlLoading` allowlisting only `file:///android_asset/` inside WebView, delegating `https:` / `geo:` links externally via `Intent.ACTION_VIEW`, and blocking other schemes (with zero `INTERNET` permission in `AndroidManifest.xml`).
- **Enhancement module (`#ee346-enhancements`)**:
  - Storage keys: `ee_tour_mode` (`guided` | `free`), `ee_perf_mode` (`perf` | `balanced` | `high`), `ee_show_fps` (`1` | `0`), plus explicit **حذف بيانات الاستكشاف** reset action (`egyptWorldProgress`, `ee_visited`, `ee_tour_mode`, `ee_perf_mode`, `ee_show_fps`, `egyptWorldSave`).
  - Live `requestAnimationFrame` FPS + mode pill inside `#wov` when `ee_show_fps === '1'`.
  - All 6 world cards show real-world coordinates, external `OpenStreetMap` links (`rel="noopener noreferrer"`), and collapsible **مصادر ومراجع العالم** (`LICENSES.md` / UNESCO / Ministry of Tourism & Antiquities).
- **SW cache**: `egypt-eternal-v344` / `egypt-eternal-photos-v344` (`sw.js` and `web/sw.js` byte-identical; `index.html` and `www/index.html` byte-identical).

## UX Polish Pass (v345)
- Removed double-sticky collision by setting `#eeTabs` to `position:static`, added global `:focus-visible`, 44px `<summary>` tap targets, and tactile `:active` feedback.
- Extended `#ee346-enhancements` with `mountUxChrome()`: reading progress bar (`#ee347Prog`), font scale controls (`ee_font_scale`), search clear button (`#ee347ClearQ`), `#bottomNav` scroll-spy, and non-blocking toast (`#ee347Toast`).
- Bumped SW cache to `egypt-eternal-v345` / `egypt-eternal-photos-v345` (`sw.js` and `web/sw.js` mirrored; `index.html` and `www/index.html` mirrored).
