# home-ecosystem

Downstream ecosystem compatibility CI for **[Home](https://github.com/home-lang/home)**, covering Chris Breuer's active public repositories and GitHub organizations — including Stacks, STX, Pantry, Den, Craft, Pickier, Crosswind, Mail OS, personal projects, active owned forks, and Zig libraries.

Every **Home version release** (`v*` tag push) and manual dispatch runs the pinned reusable workflow in this repository against the **exact Home commit** and its unified `home` binary (built with the embedded `zig-js` runtime).

<p>
  <a href="https://home-lang.github.io/home-ecosystem/">Live STX Dashboard</a> ·
  <a href="https://github.com/home-lang/home">Home Compiler &amp; Runtime</a> ·
  <a href="https://github.com/home-lang/home/actions/workflows/ecosystem.yml">Release CI Runs</a> ·
  <a href="inventory.json">Tracked Inventory</a> ·
  <a href="config.json">Configuration</a>
</p>

---

<!-- ECOSYSTEM_STATUS:START -->
## Ecosystem Compatibility Status

> [!NOTE]
> **Baseline snapshot (`2026-11-09`, Home [`6a281236a2`](https://github.com/home-lang/home/commit/6a281236a212e12723a2fe05a851f16ab89c5cd8)):** Seeded from the latest pre-transfer `zig-js` + Home run while the first `home-ecosystem` CI run completes. This table updates automatically on every completed `home-ecosystem` run and Home version release.

### Summary

| Metric | Value |
| --- | ---: |
| Tracked repositories | **246** |
| Measured repositories | **202 / 246** |
| Candidate JS/TS check pass rate (Home) | **10.4%** (907 / 8,721 checks) |
| Bun-passing parity (Home vs Reference Bun) | **10.4%** (168 / 1,623 Bun-passing checks; 1,455 Home gaps, 2,114 upstream-broken) |
| ✅ Fully passing | 0 |
| 🟡 Partially working | 121 |
| ❌ Failing | 48 |
| ⚠️ Unsupported | 7 |
| 🚫 Setup blocked | 0 |
| ⚙️ Native Zig only | 19 |
| ➖ Not applicable | 7 |
| ⏳ Pending | 44 |

### Priority Integrations

| Repository | Language | Status | Works | Home checks | Reference (Bun) | Details |
| --- | --- | --- | ---: | ---: | ---: | --- |
| [stacksjs/stacks](https://github.com/stacksjs/stacks) | TypeScript | 🟡 Partial | **9%** | 55/625 | 24/275 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--stacks/) |
| [stacksjs/stx](https://github.com/stacksjs/stx) | TypeScript | 🟡 Partial | **2%** | 14/747 | 247/255 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--stx/) |
| [pantry-pm/pantry](https://github.com/pantry-pm/pantry) | TypeScript | 🟡 Partial | **8%** | 3/36 | 15/21 | [Report](https://home-lang.github.io/home-ecosystem/repos/pantry-pm--pantry/) |
| [stacksjs/harness](https://github.com/stacksjs/harness) | HTML | 🟡 Partial | **6%** | 3/49 | 10/20 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--harness/) |

### By Organization

| Organization | Repos | ✅ Pass | 🟡 Partial | ❌/⚠️/🚫 Gaps | ⚙️ Zig / ➖ N/A | Candidate Pass % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [stacksjs](https://github.com/stacksjs) | 164 | 0 | 106 | 38 | 20 | 11% (874/8279) |
| [zig-utils](https://github.com/zig-utils) | 26 | 0 | 2 | 2 | 22 | 25% (3/12) |
| [hqorgs](https://github.com/hqorgs) | 18 | 0 | 0 | 0 | 18 | — |
| [chrisbbreuer](https://github.com/chrisbbreuer) | 16 | 0 | 5 | 7 | 4 | 6% (10/165) |
| [ow3org](https://github.com/ow3org) | 7 | 0 | 1 | 4 | 2 | 3% (1/30) |
| [home-lang](https://github.com/home-lang) | 5 | 0 | 0 | 2 | 3 | 0% (0/3) |
| [mail-os](https://github.com/mail-os) | 2 | 0 | 1 | 0 | 1 | 15% (2/13) |
| [ReviewOS](https://github.com/ReviewOS) | 2 | 0 | 1 | 1 | 0 | 5% (2/38) |
| [craft-native](https://github.com/craft-native) | 1 | 0 | 1 | 0 | 0 | 9% (8/89) |
| [den-shell](https://github.com/den-shell) | 1 | 0 | 1 | 0 | 0 | 20% (1/5) |
| [national-park-service](https://github.com/national-park-service) | 1 | 0 | 0 | 1 | 0 | 0% (0/3) |
| [pantry-pm](https://github.com/pantry-pm) | 1 | 0 | 1 | 0 | 0 | 8% (3/36) |
| [pickier](https://github.com/pickier) | 1 | 0 | 1 | 0 | 0 | 5% (1/19) |
| [theopenfarm](https://github.com/theopenfarm) | 1 | 0 | 1 | 0 | 0 | 7% (2/29) |

### Top Ecosystem Blockers

| Category | Candidate Checks | Affected Repos | Bun-Passing Gaps |
| --- | ---: | ---: | ---: |
| Missing build output (dist/) | 2,805 | 146 | 0 |
| Package build failed (see log) | 1,467 | 159 | 740 |
| Module init failed (see log) | 1,419 | 111 | 0 |
| Unsupported test runner or flag | 949 | 151 | 551 |
| Missing tool or package binary | 452 | 57 | 18 |
| Memory limit exceeded (RSS) | 351 | 50 | 54 |
| TypeScript typecheck error | 193 | 47 | 13 |
| Test suite failed (see log) | 109 | 45 | 29 |

### All Tracked Repositories (246)

Status legend: ✅ **Passing** (100% of candidate checks pass on Home) · 🟡 **Partial** (some candidate checks pass) · ❌ **Failing** (0% pass) · ⚠️ **Unsupported** (missing host API/test scheduler) · 🚫 **Blocked** (dependency/setup failed) · ⚙️ **Native Zig** (built with `zig build`, separate from JS/TS runtime) · ➖ **N/A** (no JS/TS/Zig consumer) · ⏳ **Pending** (awaiting first measurement).

| Repository | Language | Status | Works | Home checks | Reference (Bun) | Details |
| --- | --- | --- | ---: | ---: | ---: | --- |
| [chrisbbreuer/.github](https://github.com/chrisbbreuer/.github) | Other | ➖ N/A | — | No JS/TS/Zig consumer | — | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--.github/) |
| [chrisbbreuer/bun](https://github.com/chrisbbreuer/bun) | Rust | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--bun/) |
| [chrisbbreuer/dotfiles](https://github.com/chrisbbreuer/dotfiles) | Shell | ⚠️ Unsupported | — | Unsupported | — | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--dotfiles/) |
| [chrisbbreuer/erbamarkets](https://github.com/chrisbbreuer/erbamarkets) | TypeScript | 🟡 Partial | 6% | 2/31 | 5/14 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--erbamarkets/) |
| [chrisbbreuer/fsevents](https://github.com/chrisbbreuer/fsevents) | Other | ❌ Failing | 0% | 0/3 | 0/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--fsevents/) |
| [chrisbbreuer/marioadrion](https://github.com/chrisbbreuer/marioadrion) | HTML | 🟡 Partial | 7% | 2/28 | 5/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--marioadrion/) |
| [chrisbbreuer/predicthq](https://github.com/chrisbbreuer/predicthq) | TypeScript | 🟡 Partial | 6% | 2/34 | 4/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--predicthq/) |
| [chrisbbreuer/rolldown-plugin-dts](https://github.com/chrisbbreuer/rolldown-plugin-dts) | Other | ❌ Failing | 0% | 0/9 | 0/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--rolldown-plugin-dts/) |
| [chrisbbreuer/rollup-plugin-dts](https://github.com/chrisbbreuer/rollup-plugin-dts) | Other | ❌ Failing | 0% | 0/5 | 2/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--rollup-plugin-dts/) |
| [chrisbbreuer/site](https://github.com/chrisbbreuer/site) | HTML | 🟡 Partial | 6% | 2/34 | 4/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--site/) |
| [chrisbbreuer/tsup](https://github.com/chrisbbreuer/tsup) | TypeScript | ❌ Failing | 0% | 0/6 | 0/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--tsup/) |
| [chrisbbreuer/vcs](https://github.com/chrisbbreuer/vcs) | TypeScript | ❌ Failing | 0% | 0/8 | 3/5 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--vcs/) |
| [chrisbbreuer/very-good-adblock](https://github.com/chrisbbreuer/very-good-adblock) | HTML | 🟡 Partial | 50% | 2/4 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--very-good-adblock/) |
| [chrisbbreuer/votescape](https://github.com/chrisbbreuer/votescape) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--votescape/) |
| [chrisbbreuer/vue-bun-issue](https://github.com/chrisbbreuer/vue-bun-issue) | Vue | ❌ Failing | 0% | 0/3 | 0/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--vue-bun-issue/) |
| [chrisbbreuer/zstd](https://github.com/chrisbbreuer/zstd) | C | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/chrisbbreuer--zstd/) |
| [craft-native/craft](https://github.com/craft-native/craft) | Zig | 🟡 Partial | 9% | 8/89 | 15/34 | [Report](https://home-lang.github.io/home-ecosystem/repos/craft-native--craft/) |
| [den-shell/den](https://github.com/den-shell/den) | Zig | 🟡 Partial | 20% | 1/5 | 1/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/den-shell--den/) |
| [home-lang/.github](https://github.com/home-lang/.github) | Other | ➖ N/A | — | No JS/TS/Zig consumer | — | [Report](https://home-lang.github.io/home-ecosystem/repos/home-lang--.github/) |
| [home-lang/ballerburg](https://github.com/home-lang/ballerburg) | JavaScript | ❌ Failing | 0% | 0/3 | 0/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/home-lang--ballerburg/) |
| [home-lang/flappy-bird](https://github.com/home-lang/flappy-bird) | Other | ➖ N/A | — | No JS/TS/Zig consumer | — | [Report](https://home-lang.github.io/home-ecosystem/repos/home-lang--flappy-bird/) |
| [home-lang/generals](https://github.com/home-lang/generals) | HTML | ❌ Native Zig | 0% (Zig) | 0/2 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/home-lang--generals/) |
| [home-lang/home-os](https://github.com/home-lang/home-os) | Shell | ⚠️ Unsupported | — | Unsupported | — | [Report](https://home-lang.github.io/home-ecosystem/repos/home-lang--home-os/) |
| [hqorgs/.github](https://github.com/hqorgs/.github) | Other | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--.github/) |
| [hqorgs/analyticshq](https://github.com/hqorgs/analyticshq) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--analyticshq/) |
| [hqorgs/bughq](https://github.com/hqorgs/bughq) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--bughq/) |
| [hqorgs/bughq-laravel](https://github.com/hqorgs/bughq-laravel) | PHP | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--bughq-laravel/) |
| [hqorgs/bughq-php](https://github.com/hqorgs/bughq-php) | PHP | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--bughq-php/) |
| [hqorgs/commshq](https://github.com/hqorgs/commshq) | HTML | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--commshq/) |
| [hqorgs/hq.support](https://github.com/hqorgs/hq.support) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--hq.support/) |
| [hqorgs/hqorgs.com](https://github.com/hqorgs/hqorgs.com) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--hqorgs.com/) |
| [hqorgs/laravel-loghq](https://github.com/hqorgs/laravel-loghq) | PHP | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--laravel-loghq/) |
| [hqorgs/laravel-reportshq](https://github.com/hqorgs/laravel-reportshq) | PHP | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--laravel-reportshq/) |
| [hqorgs/loghq](https://github.com/hqorgs/loghq) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--loghq/) |
| [hqorgs/loghq-stacks](https://github.com/hqorgs/loghq-stacks) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--loghq-stacks/) |
| [hqorgs/mapshq](https://github.com/hqorgs/mapshq) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--mapshq/) |
| [hqorgs/php-loghq](https://github.com/hqorgs/php-loghq) | PHP | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--php-loghq/) |
| [hqorgs/projectshq](https://github.com/hqorgs/projectshq) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--projectshq/) |
| [hqorgs/statushq](https://github.com/hqorgs/statushq) | HTML | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--statushq/) |
| [hqorgs/statushq-laravel](https://github.com/hqorgs/statushq-laravel) | PHP | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--statushq-laravel/) |
| [hqorgs/ts-bughq](https://github.com/hqorgs/ts-bughq) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/hqorgs--ts-bughq/) |
| [mail-os/mail](https://github.com/mail-os/mail) | Zig | 🟡 Partial | 15% | 2/13 | 9/9 | [Report](https://home-lang.github.io/home-ecosystem/repos/mail-os--mail/) |
| [mail-os/mail-app](https://github.com/mail-os/mail-app) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/mail-os--mail-app/) |
| [national-park-service/fonts](https://github.com/national-park-service/fonts) | TypeScript | ❌ Failing | 0% | 0/3 | 0/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/national-park-service--fonts/) |
| [ow3org/.github](https://github.com/ow3org/.github) | Other | ➖ N/A | — | No JS/TS/Zig consumer | — | [Report](https://home-lang.github.io/home-ecosystem/repos/ow3org--.github/) |
| [ow3org/composable-starter](https://github.com/ow3org/composable-starter) | JavaScript | ❌ Failing | 0% | 0/6 | 0/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/ow3org--composable-starter/) |
| [ow3org/deep-unref-vue](https://github.com/ow3org/deep-unref-vue) | TypeScript | ❌ Failing | 0% | 0/6 | 0/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/ow3org--deep-unref-vue/) |
| [ow3org/renovate-config](https://github.com/ow3org/renovate-config) | Other | ➖ N/A | — | No JS/TS/Zig consumer | — | [Report](https://home-lang.github.io/home-ecosystem/repos/ow3org--renovate-config/) |
| [ow3org/ts-starter](https://github.com/ow3org/ts-starter) | JavaScript | 🟡 Partial | 17% | 1/6 | 0/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/ow3org--ts-starter/) |
| [ow3org/vue-starter](https://github.com/ow3org/vue-starter) | JavaScript | ❌ Failing | 0% | 0/8 | 0/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/ow3org--vue-starter/) |
| [ow3org/web-components-starter](https://github.com/ow3org/web-components-starter) | JavaScript | ❌ Failing | 0% | 0/4 | 0/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/ow3org--web-components-starter/) |
| [pantry-pm/pantry](https://github.com/pantry-pm/pantry) | TypeScript | 🟡 Partial | 8% | 3/36 | 15/21 | [Report](https://home-lang.github.io/home-ecosystem/repos/pantry-pm--pantry/) |
| [pickier/pickier](https://github.com/pickier/pickier) | TypeScript | 🟡 Partial | 5% | 1/19 | 9/11 | [Report](https://home-lang.github.io/home-ecosystem/repos/pickier--pickier/) |
| [ReviewOS/app](https://github.com/ReviewOS/app) | TypeScript | ❌ Failing | 0% | 0/3 | 1/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/ReviewOS--app/) |
| [ReviewOS/reviewos.org](https://github.com/ReviewOS/reviewos.org) | TypeScript | 🟡 Partial | 6% | 2/35 | 4/17 | [Report](https://home-lang.github.io/home-ecosystem/repos/ReviewOS--reviewos.org/) |
| [stacksjs/.github](https://github.com/stacksjs/.github) | TypeScript | ⚠️ Unsupported | — | Unsupported | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--.github/) |
| [stacksjs/action-releaser](https://github.com/stacksjs/action-releaser) | TypeScript | ❌ Failing | 0% | 0/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--action-releaser/) |
| [stacksjs/barista](https://github.com/stacksjs/barista) | TypeScript | ❌ Failing | 0% | 0/3 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--barista/) |
| [stacksjs/bench-review](https://github.com/stacksjs/bench-review) | TypeScript | 🟡 Partial | 7% | 2/30 | 5/13 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bench-review/) |
| [stacksjs/besting](https://github.com/stacksjs/besting) | TypeScript | 🟡 Partial | 9% | 1/11 | 3/8 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--besting/) |
| [stacksjs/better-dx](https://github.com/stacksjs/better-dx) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--better-dx/) |
| [stacksjs/browser](https://github.com/stacksjs/browser) | TypeScript | 🟡 Partial | 10% | 2/21 | 5/10 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--browser/) |
| [stacksjs/buddy](https://github.com/stacksjs/buddy) | TypeScript | 🟡 Partial | 14% | 1/7 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--buddy/) |
| [stacksjs/buddy-wheels](https://github.com/stacksjs/buddy-wheels) | TypeScript | 🟡 Partial | 10% | 2/21 | 4/10 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--buddy-wheels/) |
| [stacksjs/bumpx](https://github.com/stacksjs/bumpx) | TypeScript | 🟡 Partial | 6% | 1/16 | 8/8 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bumpx/) |
| [stacksjs/bun](https://github.com/stacksjs/bun) | Rust | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun/) |
| [stacksjs/bun-git-hooks](https://github.com/stacksjs/bun-git-hooks) | TypeScript | 🟡 Partial | 14% | 1/7 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-git-hooks/) |
| [stacksjs/bun-plugin-auto-imports](https://github.com/stacksjs/bun-plugin-auto-imports) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-plugin-auto-imports/) |
| [stacksjs/bun-plugin-dotenvx](https://github.com/stacksjs/bun-plugin-dotenvx) | TypeScript | ❌ Failing | 0% | 0/8 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-plugin-dotenvx/) |
| [stacksjs/bun-plugin-dtsx](https://github.com/stacksjs/bun-plugin-dtsx) | TypeScript | ❌ Failing | 0% | 0/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-plugin-dtsx/) |
| [stacksjs/bun-plugin-markdown](https://github.com/stacksjs/bun-plugin-markdown) | TypeScript | 🟡 Partial | 14% | 1/7 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-plugin-markdown/) |
| [stacksjs/bun-plugin-unocss](https://github.com/stacksjs/bun-plugin-unocss) | TypeScript | ❌ Failing | 0% | 0/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-plugin-unocss/) |
| [stacksjs/bun-query-builder](https://github.com/stacksjs/bun-query-builder) | TypeScript | 🟡 Partial | 10% | 2/20 | 4/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-query-builder/) |
| [stacksjs/bun-queue](https://github.com/stacksjs/bun-queue) | TypeScript | 🟡 Partial | 7% | 1/14 | 1/9 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-queue/) |
| [stacksjs/bun-router](https://github.com/stacksjs/bun-router) | TypeScript | 🟡 Partial | 8% | 1/13 | 5/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-router/) |
| [stacksjs/bun-unocss](https://github.com/stacksjs/bun-unocss) | Other | 🟡 Partial | 8% | 18/237 | 3/88 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-unocss/) |
| [stacksjs/bun-unocss-issue](https://github.com/stacksjs/bun-unocss-issue) | Vue | ❌ Failing | 0% | 0/2 | 0/1 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bun-unocss-issue/) |
| [stacksjs/bunfig](https://github.com/stacksjs/bunfig) | TypeScript | 🟡 Partial | 20% | 3/15 | 5/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bunfig/) |
| [stacksjs/bunpress](https://github.com/stacksjs/bunpress) | TypeScript | 🟡 Partial | 31% | 4/13 | 6/7 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--bunpress/) |
| [stacksjs/calendar](https://github.com/stacksjs/calendar) | TypeScript | ❌ Failing | 0% | 0/3 | 2/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--calendar/) |
| [stacksjs/candle-commerce](https://github.com/stacksjs/candle-commerce) | TypeScript | 🟡 Partial | 13% | 83/659 | 152/267 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--candle-commerce/) |
| [stacksjs/car-rental](https://github.com/stacksjs/car-rental) | TypeScript | 🟡 Partial | 7% | 46/617 | 28/241 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--car-rental/) |
| [stacksjs/cursio](https://github.com/stacksjs/cursio) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--cursio/) |
| [stacksjs/dakine](https://github.com/stacksjs/dakine) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--dakine/) |
| [stacksjs/dashboard](https://github.com/stacksjs/dashboard) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--dashboard/) |
| [stacksjs/date-picker](https://github.com/stacksjs/date-picker) | TypeScript | ❌ Failing | 0% | 0/6 | 1/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--date-picker/) |
| [stacksjs/devtools](https://github.com/stacksjs/devtools) | Vue | 🟡 Partial | 9% | 1/11 | 3/8 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--devtools/) |
| [stacksjs/drone](https://github.com/stacksjs/drone) | HTML | 🟡 Partial | 4% | 1/27 | 4/15 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--drone/) |
| [stacksjs/dtsx](https://github.com/stacksjs/dtsx) | TypeScript | 🟡 Partial | 11% | 5/47 | 15/23 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--dtsx/) |
| [stacksjs/dtsx.org](https://github.com/stacksjs/dtsx.org) | TypeScript | 🟡 Partial | 11% | 2/18 | 6/9 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--dtsx.org/) |
| [stacksjs/dynamodb-client](https://github.com/stacksjs/dynamodb-client) | TypeScript | 🟡 Partial | 14% | 2/14 | 6/7 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--dynamodb-client/) |
| [stacksjs/dynamodb-tooling](https://github.com/stacksjs/dynamodb-tooling) | TypeScript | 🟡 Partial | 17% | 1/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--dynamodb-tooling/) |
| [stacksjs/everything](https://github.com/stacksjs/everything) | TypeScript | ⚠️ Unsupported | 0% | 0/1 | 0/1 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--everything/) |
| [stacksjs/fonts](https://github.com/stacksjs/fonts) | CSS | ⚠️ Unsupported | 0% | 0/1 | 0/1 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--fonts/) |
| [stacksjs/food-market](https://github.com/stacksjs/food-market) | TypeScript | 🟡 Partial | 9% | 56/622 | 44/242 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--food-market/) |
| [stacksjs/GitHarbor](https://github.com/stacksjs/GitHarbor) | TypeScript | ❌ Failing | 0% | 0/1 | 0/1 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--GitHarbor/) |
| [stacksjs/gitit](https://github.com/stacksjs/gitit) | TypeScript | 🟡 Partial | 33% | 2/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--gitit/) |
| [stacksjs/gitlint](https://github.com/stacksjs/gitlint) | TypeScript | 🟡 Partial | 33% | 2/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--gitlint/) |
| [stacksjs/guardian](https://github.com/stacksjs/guardian) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--guardian/) |
| [stacksjs/harness](https://github.com/stacksjs/harness) | HTML | 🟡 Partial | 6% | 3/49 | 10/20 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--harness/) |
| [stacksjs/homebrew-tap](https://github.com/stacksjs/homebrew-tap) | JavaScript | ⚠️ Unsupported | — | Unsupported | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--homebrew-tap/) |
| [stacksjs/hoodies](https://github.com/stacksjs/hoodies) | TypeScript | ❌ Failing | 0% | 0/1 | 1/1 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--hoodies/) |
| [stacksjs/hush](https://github.com/stacksjs/hush) | TypeScript | 🟡 Partial | 33% | 1/3 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--hush/) |
| [stacksjs/image-optimization](https://github.com/stacksjs/image-optimization) | TypeScript | 🟡 Partial | 33% | 1/3 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--image-optimization/) |
| [stacksjs/launchpad](https://github.com/stacksjs/launchpad) | TypeScript | ❌ Failing | 0% | 0/3 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--launchpad/) |
| [stacksjs/lessonstack](https://github.com/stacksjs/lessonstack) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--lessonstack/) |
| [stacksjs/localtunnels](https://github.com/stacksjs/localtunnels) | TypeScript | 🟡 Partial | 24% | 4/17 | 11/11 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--localtunnels/) |
| [stacksjs/logsmith](https://github.com/stacksjs/logsmith) | TypeScript | 🟡 Partial | 8% | 1/12 | 5/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--logsmith/) |
| [stacksjs/mediax](https://github.com/stacksjs/mediax) | Other | ➖ N/A | — | No JS/TS/Zig consumer | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--mediax/) |
| [stacksjs/paweldregan](https://github.com/stacksjs/paweldregan) | HTML | 🟡 Partial | 3% | 1/35 | 5/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--paweldregan/) |
| [stacksjs/pet-store](https://github.com/stacksjs/pet-store) | TypeScript | 🟡 Partial | 20% | 128/634 | 87/246 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--pet-store/) |
| [stacksjs/php-spreadsheets](https://github.com/stacksjs/php-spreadsheets) | PHP | ➖ N/A | — | No JS/TS/Zig consumer | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--php-spreadsheets/) |
| [stacksjs/pomodoro](https://github.com/stacksjs/pomodoro) | TypeScript | ❌ Failing | 0% | 0/3 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--pomodoro/) |
| [stacksjs/post](https://github.com/stacksjs/post) | TypeScript | 🟡 Partial | 10% | 2/21 | 4/12 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--post/) |
| [stacksjs/postline](https://github.com/stacksjs/postline) | HTML | 🟡 Partial | 6% | 2/34 | 4/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--postline/) |
| [stacksjs/projects](https://github.com/stacksjs/projects) | TypeScript | 🟡 Partial | 9% | 56/622 | 51/242 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--projects/) |
| [stacksjs/protocol](https://github.com/stacksjs/protocol) | TypeScript | 🟡 Partial | 50% | 1/2 | 1/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--protocol/) |
| [stacksjs/rappid](https://github.com/stacksjs/rappid) | HTML | 🟡 Partial | 6% | 2/35 | 6/17 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--rappid/) |
| [stacksjs/raycast](https://github.com/stacksjs/raycast) | TypeScript | ❌ Failing | 0% | 0/4 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--raycast/) |
| [stacksjs/redline](https://github.com/stacksjs/redline) | Vue | ❌ Failing | 0% | 0/4 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--redline/) |
| [stacksjs/remote-desk](https://github.com/stacksjs/remote-desk) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--remote-desk/) |
| [stacksjs/repo-dashboard](https://github.com/stacksjs/repo-dashboard) | TypeScript | ❌ Failing | 0% | 0/2 | 1/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--repo-dashboard/) |
| [stacksjs/reportshq](https://github.com/stacksjs/reportshq) | HTML | 🟡 Partial | 2% | 1/40 | 6/18 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--reportshq/) |
| [stacksjs/rfcs](https://github.com/stacksjs/rfcs) | TypeScript | 🟡 Partial | 50% | 1/2 | 2/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--rfcs/) |
| [stacksjs/rpx](https://github.com/stacksjs/rpx) | TypeScript | 🟡 Partial | 9% | 2/23 | 7/12 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--rpx/) |
| [stacksjs/sponsors](https://github.com/stacksjs/sponsors) | TypeScript | ❌ Failing | 0% | 0/1 | 1/1 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--sponsors/) |
| [stacksjs/stackblitz](https://github.com/stacksjs/stackblitz) | TypeScript | 🟡 Partial | 33% | 1/3 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--stackblitz/) |
| [stacksjs/stacks](https://github.com/stacksjs/stacks) | TypeScript | 🟡 Partial | 9% | 55/625 | 24/275 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--stacks/) |
| [stacksjs/stamped](https://github.com/stacksjs/stamped) | TypeScript | 🟡 Partial | 9% | 58/630 | 118/246 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--stamped/) |
| [stacksjs/stx](https://github.com/stacksjs/stx) | TypeScript | 🟡 Partial | 2% | 14/747 | 247/255 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--stx/) |
| [stacksjs/system-cleaner](https://github.com/stacksjs/system-cleaner) | HTML | 🟡 Partial | 23% | 7/30 | 11/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--system-cleaner/) |
| [stacksjs/table](https://github.com/stacksjs/table) | TypeScript | ❌ Failing | 0% | 0/3 | 2/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--table/) |
| [stacksjs/texts](https://github.com/stacksjs/texts) | HTML | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--texts/) |
| [stacksjs/texts-downloads](https://github.com/stacksjs/texts-downloads) | Other | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--texts-downloads/) |
| [stacksjs/the-settlers-iii-remake](https://github.com/stacksjs/the-settlers-iii-remake) | TypeScript | 🟡 Partial | 5% | 1/21 | 4/10 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--the-settlers-iii-remake/) |
| [stacksjs/tinkerbelle](https://github.com/stacksjs/tinkerbelle) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--tinkerbelle/) |
| [stacksjs/tipami](https://github.com/stacksjs/tipami) | HTML | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--tipami/) |
| [stacksjs/tlsx](https://github.com/stacksjs/tlsx) | TypeScript | 🟡 Partial | 31% | 4/13 | 7/8 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--tlsx/) |
| [stacksjs/token-marketplace](https://github.com/stacksjs/token-marketplace) | TypeScript | 🟡 Partial | 10% | 54/568 | 50/236 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--token-marketplace/) |
| [stacksjs/trifitla](https://github.com/stacksjs/trifitla) | HTML | 🟡 Partial | 6% | 2/35 | 5/17 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--trifitla/) |
| [stacksjs/ts-aax](https://github.com/stacksjs/ts-aax) | TypeScript | ❌ Failing | 0% | 0/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-aax/) |
| [stacksjs/ts-analytics](https://github.com/stacksjs/ts-analytics) | TypeScript | 🟡 Partial | 30% | 3/10 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-analytics/) |
| [stacksjs/ts-audio](https://github.com/stacksjs/ts-audio) | TypeScript | 🟡 Partial | 17% | 6/36 | 18/21 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-audio/) |
| [stacksjs/ts-auth](https://github.com/stacksjs/ts-auth) | TypeScript | 🟡 Partial | 33% | 2/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-auth/) |
| [stacksjs/ts-avif](https://github.com/stacksjs/ts-avif) | TypeScript | ❌ Failing | 0% | 0/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-avif/) |
| [stacksjs/ts-backups](https://github.com/stacksjs/ts-backups) | TypeScript | ❌ Failing | 0% | 0/7 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-backups/) |
| [stacksjs/ts-bmp](https://github.com/stacksjs/ts-bmp) | TypeScript | 🟡 Partial | 20% | 1/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-bmp/) |
| [stacksjs/ts-broadcasting](https://github.com/stacksjs/ts-broadcasting) | TypeScript | 🟡 Partial | 25% | 2/8 | 5/5 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-broadcasting/) |
| [stacksjs/ts-cache](https://github.com/stacksjs/ts-cache) | TypeScript | 🟡 Partial | 17% | 1/6 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-cache/) |
| [stacksjs/ts-charts](https://github.com/stacksjs/ts-charts) | TypeScript | 🟡 Partial | 17% | 27/155 | 64/71 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-charts/) |
| [stacksjs/ts-cli](https://github.com/stacksjs/ts-cli) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-cli/) |
| [stacksjs/ts-clone](https://github.com/stacksjs/ts-clone) | TypeScript | 🟡 Partial | 20% | 1/5 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-clone/) |
| [stacksjs/ts-cloud](https://github.com/stacksjs/ts-cloud) | TypeScript | 🟡 Partial | 14% | 4/28 | 12/12 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-cloud/) |
| [stacksjs/ts-collect](https://github.com/stacksjs/ts-collect) | TypeScript | 🟡 Partial | 17% | 1/6 | 4/4 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-collect/) |
| [stacksjs/ts-countries](https://github.com/stacksjs/ts-countries) | TypeScript | 🟡 Partial | 20% | 1/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-countries/) |
| [stacksjs/ts-css](https://github.com/stacksjs/ts-css) | TypeScript | 🟡 Partial | 7% | 1/15 | 5/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-css/) |
| [stacksjs/ts-css-legacy](https://github.com/stacksjs/ts-css-legacy) | TypeScript | ❌ Failing | 0% | 0/10 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-css-legacy/) |
| [stacksjs/ts-datetime](https://github.com/stacksjs/ts-datetime) | TypeScript | 🟡 Partial | 20% | 1/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-datetime/) |
| [stacksjs/ts-dns](https://github.com/stacksjs/ts-dns) | TypeScript | 🟡 Partial | 17% | 1/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-dns/) |
| [stacksjs/ts-error-handling](https://github.com/stacksjs/ts-error-handling) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-error-handling/) |
| [stacksjs/ts-faker](https://github.com/stacksjs/ts-faker) | TypeScript | 🟡 Partial | 25% | 52/212 | 55/104 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-faker/) |
| [stacksjs/ts-fonts](https://github.com/stacksjs/ts-fonts) | TypeScript | ❌ Failing | 0% | 0/7 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-fonts/) |
| [stacksjs/ts-gif](https://github.com/stacksjs/ts-gif) | TypeScript | ❌ Failing | 0% | 0/5 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-gif/) |
| [stacksjs/ts-git-lfs](https://github.com/stacksjs/ts-git-lfs) | TypeScript | 🟡 Partial | 33% | 2/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-git-lfs/) |
| [stacksjs/ts-health](https://github.com/stacksjs/ts-health) | TypeScript | 🟡 Partial | 12% | 2/16 | 3/5 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-health/) |
| [stacksjs/ts-heic](https://github.com/stacksjs/ts-heic) | TypeScript | 🟡 Partial | 20% | 1/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-heic/) |
| [stacksjs/ts-http](https://github.com/stacksjs/ts-http) | TypeScript | 🟡 Partial | 17% | 3/18 | 6/9 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-http/) |
| [stacksjs/ts-i18n](https://github.com/stacksjs/ts-i18n) | TypeScript | 🟡 Partial | 28% | 7/25 | 1/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-i18n/) |
| [stacksjs/ts-images](https://github.com/stacksjs/ts-images) | TypeScript | 🟡 Partial | 18% | 4/22 | 6/12 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-images/) |
| [stacksjs/ts-inputs](https://github.com/stacksjs/ts-inputs) | TypeScript | 🟡 Partial | 20% | 3/15 | 4/7 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-inputs/) |
| [stacksjs/ts-jpeg](https://github.com/stacksjs/ts-jpeg) | TypeScript | 🟡 Partial | 20% | 1/5 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-jpeg/) |
| [stacksjs/ts-logs](https://github.com/stacksjs/ts-logs) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-logs/) |
| [stacksjs/ts-maps](https://github.com/stacksjs/ts-maps) | TypeScript | 🟡 Partial | 31% | 22/71 | 27/28 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-maps/) |
| [stacksjs/ts-md](https://github.com/stacksjs/ts-md) | TypeScript | 🟡 Partial | 50% | 3/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-md/) |
| [stacksjs/ts-ndarray](https://github.com/stacksjs/ts-ndarray) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-ndarray/) |
| [stacksjs/ts-numbers](https://github.com/stacksjs/ts-numbers) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-numbers/) |
| [stacksjs/ts-open-api](https://github.com/stacksjs/ts-open-api) | TypeScript | 🟡 Partial | 17% | 1/6 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-open-api/) |
| [stacksjs/ts-png](https://github.com/stacksjs/ts-png) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-png/) |
| [stacksjs/ts-presentation](https://github.com/stacksjs/ts-presentation) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-presentation/) |
| [stacksjs/ts-printers](https://github.com/stacksjs/ts-printers) | TypeScript | ❌ Failing | 0% | 0/7 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-printers/) |
| [stacksjs/ts-punycode](https://github.com/stacksjs/ts-punycode) | TypeScript | 🟡 Partial | 20% | 1/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-punycode/) |
| [stacksjs/ts-qr-codes](https://github.com/stacksjs/ts-qr-codes) | TypeScript | 🟡 Partial | 10% | 2/20 | 8/12 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-qr-codes/) |
| [stacksjs/ts-rate-limiter](https://github.com/stacksjs/ts-rate-limiter) | TypeScript | 🟡 Partial | 17% | 1/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-rate-limiter/) |
| [stacksjs/ts-remote-desk](https://github.com/stacksjs/ts-remote-desk) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-remote-desk/) |
| [stacksjs/ts-security](https://github.com/stacksjs/ts-security) | TypeScript | 🟡 Partial | 14% | 10/71 | 31/42 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-security/) |
| [stacksjs/ts-sftp](https://github.com/stacksjs/ts-sftp) | TypeScript | 🟡 Partial | 33% | 2/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-sftp/) |
| [stacksjs/ts-slug](https://github.com/stacksjs/ts-slug) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-slug/) |
| [stacksjs/ts-spell-check](https://github.com/stacksjs/ts-spell-check) | TypeScript | 🟡 Partial | 12% | 2/17 | 9/11 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-spell-check/) |
| [stacksjs/ts-spreadsheets](https://github.com/stacksjs/ts-spreadsheets) | TypeScript | 🟡 Partial | 33% | 2/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-spreadsheets/) |
| [stacksjs/ts-ssh](https://github.com/stacksjs/ts-ssh) | TypeScript | 🟡 Partial | 17% | 1/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-ssh/) |
| [stacksjs/ts-starter](https://github.com/stacksjs/ts-starter) | TypeScript | 🟡 Partial | 17% | 1/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-starter/) |
| [stacksjs/ts-starter-monorepo](https://github.com/stacksjs/ts-starter-monorepo) | TypeScript | 🟡 Partial | 25% | 2/8 | 5/5 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-starter-monorepo/) |
| [stacksjs/ts-svg](https://github.com/stacksjs/ts-svg) | TypeScript | ❌ Failing | 0% | 0/6 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-svg/) |
| [stacksjs/ts-syntax-highlighter](https://github.com/stacksjs/ts-syntax-highlighter) | TypeScript | 🟡 Partial | 30% | 3/10 | 6/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-syntax-highlighter/) |
| [stacksjs/ts-tokens](https://github.com/stacksjs/ts-tokens) | TypeScript | 🟡 Partial | 10% | 9/90 | 15/20 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-tokens/) |
| [stacksjs/ts-validation](https://github.com/stacksjs/ts-validation) | TypeScript | 🟡 Partial | 20% | 1/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-validation/) |
| [stacksjs/ts-vat](https://github.com/stacksjs/ts-vat) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-vat/) |
| [stacksjs/ts-video-player](https://github.com/stacksjs/ts-video-player) | TypeScript | 🟡 Partial | 14% | 2/14 | 6/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-video-player/) |
| [stacksjs/ts-videos](https://github.com/stacksjs/ts-videos) | TypeScript | 🟡 Partial | 1% | 1/72 | 14/15 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-videos/) |
| [stacksjs/ts-vpn](https://github.com/stacksjs/ts-vpn) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-vpn/) |
| [stacksjs/ts-watches](https://github.com/stacksjs/ts-watches) | TypeScript | 🟡 Partial | 30% | 6/20 | 9/9 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-watches/) |
| [stacksjs/ts-web-scraper](https://github.com/stacksjs/ts-web-scraper) | TypeScript | ❌ Failing | 0% | 0/6 | 1/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-web-scraper/) |
| [stacksjs/ts-webp](https://github.com/stacksjs/ts-webp) | TypeScript | 🟡 Partial | 40% | 2/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-webp/) |
| [stacksjs/ts-whatsapp](https://github.com/stacksjs/ts-whatsapp) | TypeScript | 🟡 Partial | 40% | 2/5 | 2/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-whatsapp/) |
| [stacksjs/ts-wysiwyg](https://github.com/stacksjs/ts-wysiwyg) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-wysiwyg/) |
| [stacksjs/ts-xml](https://github.com/stacksjs/ts-xml) | TypeScript | ❌ Failing | 0% | 0/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--ts-xml/) |
| [stacksjs/tuf-js](https://github.com/stacksjs/tuf-js) | TypeScript | 🟡 Partial | 11% | 2/19 | 10/10 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--tuf-js/) |
| [stacksjs/uplink](https://github.com/stacksjs/uplink) | HTML | 🟡 Partial | 7% | 2/28 | 5/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--uplink/) |
| [stacksjs/very-happy-dom](https://github.com/stacksjs/very-happy-dom) | TypeScript | 🟡 Partial | 12% | 1/8 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--very-happy-dom/) |
| [stacksjs/vite-plugin-dotenvx](https://github.com/stacksjs/vite-plugin-dotenvx) | TypeScript | ❌ Failing | 0% | 0/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--vite-plugin-dotenvx/) |
| [stacksjs/vite-plugin-layouts](https://github.com/stacksjs/vite-plugin-layouts) | TypeScript | ❌ Failing | 0% | 0/10 | 3/6 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--vite-plugin-layouts/) |
| [stacksjs/vite-plugin-local](https://github.com/stacksjs/vite-plugin-local) | TypeScript | ❌ Failing | 0% | 0/5 | 3/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--vite-plugin-local/) |
| [stacksjs/vite-plugin-routes](https://github.com/stacksjs/vite-plugin-routes) | TypeScript | 🟡 Partial | 7% | 1/15 | 1/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--vite-plugin-routes/) |
| [stacksjs/vite-plugin-tauri](https://github.com/stacksjs/vite-plugin-tauri) | TypeScript | ❌ Failing | 0% | 0/10 | 1/8 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--vite-plugin-tauri/) |
| [stacksjs/voide](https://github.com/stacksjs/voide) | TypeScript | ❌ Failing | 0% | 0/8 | 1/5 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--voide/) |
| [stacksjs/vpn](https://github.com/stacksjs/vpn) | TypeScript | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--vpn/) |
| [stacksjs/WebKit](https://github.com/stacksjs/WebKit) | Other | 🟡 Partial | 3% | 6/226 | 36/167 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--WebKit/) |
| [stacksjs/white-paper](https://github.com/stacksjs/white-paper) | TypeScript | ❌ Failing | 0% | 0/2 | 2/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--white-paper/) |
| [stacksjs/wildloop](https://github.com/stacksjs/wildloop) | HTML | ❌ Failing | 0% | 0/34 | 2/16 | [Report](https://home-lang.github.io/home-ecosystem/repos/stacksjs--wildloop/) |
| [theopenfarm/openfarm.ing](https://github.com/theopenfarm/openfarm.ing) | TypeScript | 🟡 Partial | 7% | 2/29 | 3/12 | [Report](https://home-lang.github.io/home-ecosystem/repos/theopenfarm--openfarm.ing/) |
| [zig-utils/.github](https://github.com/zig-utils/.github) | TypeScript | ⚠️ Unsupported | 0% | 0/1 | 1/1 | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--.github/) |
| [zig-utils/zig-anti-virus](https://github.com/zig-utils/zig-anti-virus) | Zig | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-anti-virus/) |
| [zig-utils/zig-benchmarks](https://github.com/zig-utils/zig-benchmarks) | Zig | ❌ Native Zig | 0% (Zig) | 0/2 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-benchmarks/) |
| [zig-utils/zig-bump](https://github.com/zig-utils/zig-bump) | Zig | ❌ Native Zig | 0% (Zig) | 0/2 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-bump/) |
| [zig-utils/zig-camera](https://github.com/zig-utils/zig-camera) | Zig | 🟡 Partial | 25% | 1/4 | 1/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-camera/) |
| [zig-utils/zig-changelog](https://github.com/zig-utils/zig-changelog) | Zig | ❌ Native Zig | 0% (Zig) | 0/2 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-changelog/) |
| [zig-utils/zig-cli](https://github.com/zig-utils/zig-cli) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-cli/) |
| [zig-utils/zig-config](https://github.com/zig-utils/zig-config) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-config/) |
| [zig-utils/zig-css](https://github.com/zig-utils/zig-css) | Zig | 🟡 Native Zig | 33% (Zig) | 1/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-css/) |
| [zig-utils/zig-error-handling](https://github.com/zig-utils/zig-error-handling) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-error-handling/) |
| [zig-utils/zig-faker](https://github.com/zig-utils/zig-faker) | Zig | ❌ Native Zig | 0% (Zig) | 0/2 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-faker/) |
| [zig-utils/zig-garmin](https://github.com/zig-utils/zig-garmin) | TypeScript | ❌ Failing | 0% | 0/3 | 2/2 | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-garmin/) |
| [zig-utils/zig-gc](https://github.com/zig-utils/zig-gc) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-gc/) |
| [zig-utils/zig-injection](https://github.com/zig-utils/zig-injection) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-injection/) |
| [zig-utils/zig-js](https://github.com/zig-utils/zig-js) | Zig | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-js/) |
| [zig-utils/zig-mime](https://github.com/zig-utils/zig-mime) | Zig | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-mime/) |
| [zig-utils/zig-oura](https://github.com/zig-utils/zig-oura) | TypeScript | 🟡 Partial | 50% | 2/4 | 1/3 | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-oura/) |
| [zig-utils/zig-regex](https://github.com/zig-utils/zig-regex) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-regex/) |
| [zig-utils/zig-routing](https://github.com/zig-utils/zig-routing) | Zig | ⏳ Pending | — | Awaiting run | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-routing/) |
| [zig-utils/zig-search-engine](https://github.com/zig-utils/zig-search-engine) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-search-engine/) |
| [zig-utils/zig-sftp](https://github.com/zig-utils/zig-sftp) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-sftp/) |
| [zig-utils/zig-starter](https://github.com/zig-utils/zig-starter) | Zig | ❌ Native Zig | 0% (Zig) | 0/2 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-starter/) |
| [zig-utils/zig-test-framework](https://github.com/zig-utils/zig-test-framework) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-test-framework/) |
| [zig-utils/zig-tls](https://github.com/zig-utils/zig-tls) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-tls/) |
| [zig-utils/zig-waf](https://github.com/zig-utils/zig-waf) | Zig | 🟡 Native Zig | 33% (Zig) | 1/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-waf/) |
| [zig-utils/zig-xml](https://github.com/zig-utils/zig-xml) | Zig | ✅ Native Zig | 100% (Zig) | 3/3 Zig | — | [Report](https://home-lang.github.io/home-ecosystem/repos/zig-utils--zig-xml/) |
<!-- ECOSYSTEM_STATUS:END -->

---

## Local Darwin Triage Progress (Separate from Linux CI)

Continuous local macOS arm64 triage waves (under a `1024 MiB` process-tree `phys_footprint`/RSS cap, recorded separately from Linux CI qualification in [`TRIAGE.md`](TRIAGE.md)) have covered **242 / 246** tracked repositories through Wave 26 (100% of all lightweight repos; only 4 multi-hundred-MB/multi-GB forks and asset repos remain skipped on the 16 GB Darwin host):

| Wave | Date | Scope (Repos / Focus) | Cumulative Repos | Bun-Passing Parity (Baseline Run) | Upstream PRs & Highlights |
| --- | --- | --- | ---: | ---: | --- |
| Wave 21 | 2026-12-29 | 12 Stacks/HQ apps (`car-rental`, `pet-store`, `texts`, `dashboard`, ...) | 178 / 246 | 84.6% (33/39) | [`home#1162`](https://github.com/home-lang/home/pull/1162) (`Bun.spawn` IPC, `expect` custom messages, `package.json` fallback) |
| Buddy P1/P2 | 2026-12-30 | `stacksjs/harness` deep sweep (`118` server test files + unit tests) | 178 / 246 | 83.3% (5/6) | [`home#1163`](https://github.com/home-lang/home/pull/1163), [`home#1164`](https://github.com/home-lang/home/pull/1164), [`zig-js#1303`](https://github.com/zig-utils/zig-js/pull/1303) (`115/118` server files pass, `views.test.ts` 42/42) |
| Wave 22 | 2026-12-30 | Final 12 untested TypeScript `package.json` repos | 190 / 246 | 46.2% (6/13) | [`home#1165`](https://github.com/home-lang/home/pull/1165) (`home tsc --noEmit` peak memory `-70.6%`, `2.13x` faster) |
| Wave 23 | 2026-12-31 | Final 11 non-`zig-utils` JS/TS/Vue/CSS/hybrid repos + `zig-cli` | 202 / 246 | 40.0% (2/5) | [`home#1166`](https://github.com/home-lang/home/pull/1166) (multi-chunk `zlib._processChunk` + `node-gyp` `process.config`; `fsevents` builds cleanly) |
| Wave 24 | 2026-12-31 | 12 hybrid `package.json` + `build.zig` `zig-utils` core packages | 214 / 246 | 60.0% (3/5) | [`zig-js#1304`](https://github.com/zig-utils/zig-js/pull/1304) (eval parser scratch release + compact debug locations; `@stacksjs/stx` peak footprint `-24.1%`, `zig-waf` `45/45` tests pass -> `5/5` parity) |
| Wave 25 | 2026-12-31 | Final 10 `zig-utils` repos + `stacksjs/.github` & `stacksjs/homebrew-tap` | 226 / 246 | 100.0% (1/1) | [`home#1167`](https://github.com/home-lang/home/pull/1167) (kernel-polled async `Bun.file(fd).stream()`; `zig-anti-virus` FFI suite `14/20` hang -> `19/20` pass in `0.79s`, FSEvents watch passes) |
| Wave 26 | 2027-01-01 | Final 16 lightweight untested repos + 12 post-merge flagship/gapped JS/TS repos (`home@4cfb614b2d` + `zig-js@0.2.8`) | 242 / 246 | 61.7% (29/47) stock; 100.0% (15/15) on `#1168` targets | [`home#1168`](https://github.com/home-lang/home/pull/1168) (`minizlib` handle, `image/avif` MIME, `bunfig.toml` package boundary: `fsevents` `1/1`, `guardian` `7/7`, `bunpress` `7/7` `911/911`) & [`home#1169`](https://github.com/home-lang/home/pull/1169) (`typeof globalThis extends` + `declare global` wrapper split from `#1165`); `+472` improved checks, `0` crashes, `zig-waf` `3/3`, `GitHarbor` `1/1` |
| Wave 27 | 2027-01-01 | 12 highest-gap `stacksjs` repos from Waves 8/9/16 (`ts-security`, `ts-maps`, `ts-audio`, `ts-charts`, `ts-videos`, `ts-tokens`, `ts-qr-codes`, `ts-spell-check`, `ts-faker`, `ts-watches`, `tuf-js`, `rpx` on `home@3692b47ae2` + `zig-js@0.2.8`) | 242 / 246 | 81.6% (222/272) stock (up from 50.4% prior / 10.5% baseline) | [`zig-js#1305`](https://github.com/zig-utils/zig-js/pull/1305) (GC-rooted `AsyncPromiseFrame` + negative `BigInt >>` floor fix: `ts-tokens` governance `141/141` `0` crashes, `ts-audio` Opus `8/8` bit-exact `Infinity` SNR / `285/285` tests) & [`home#1170`](https://github.com/home-lang/home/pull/1170) (`tsconfig.json` automatic JSX, `Bun.plugin` runtime hooks, `home test --conditions`: `ts-maps` React `48/48`, Svelte `52/52`, Solid `12/15` files); `ts-charts` `68/68` (`100%`), `ts-faker` `54/55` (`98.2%`), `+458` improved checks |

---

## What Runs

1. **Discover & freeze inventory:** Rediscover the profile's public organizations and active public repositories pushed within the last two years (`meemalabs` is excluded; `home-lang/home` and `home-lang/home-ecosystem` are excluded to avoid recursion). Freeze every selected default branch to its exact 40-character commit SHA.
2. **Build unified `home` binary:** Build the pinned `zig-js` static archive (`ReleaseSafe`, `-Dcpu=baseline`) and the exact tested `home-lang/home` commit's unified `home` executable (`zig build home -Dcpu=baseline -Doptimize=ReleaseSafe -Denable_jsc=false -Dtool-js-engine=zig-js`). Verify `Home.engine === "zig-js"`, `home tsc --version`, and Home's runtime/module/TypeScript integration smokes. Hash the binary and archive and verify provenance on every consumer runner.
3. **Execute every tracked package:** Inspect tracked `package.json` manifests (including private packages in public monorepos and Stacks' `storage/framework` packages). Run declared `build`, `test`, `smoke`, and `typecheck` scripts, source/export module initialization, and CLI `--help` checks.
4. **Route JS/TS through Home:** Shim `bun`, `node`, `bunx`, `npx`, `npm`, `pnpm`, and `yarn` to route JavaScript/TypeScript execution through the tested `home` binary. Package binaries resolve from installed dependencies; Bun is used separately to install dependencies with lifecycle scripts disabled. A command that exits zero without invoking Home never counts as a pass.
5. **Reference Bun lane:** In a separate clean checkout, run the same declared scripts on native Bun as reference evidence so upstream failures remain distinguishable from Home compatibility gaps.
6. **Native Zig lane:** Build native Zig repositories and their advertised `test` / `test-parallel` step, reported separately from Home JS/TS runtime compatibility.
7. **Publish auditable evidence & auto-update status:** Upload command logs, invocation events, frozen inventory, and `report.json` / `report.md`. On every completed run, the dashboard workflow refreshes the [STX ecosystem dashboard](https://home-lang.github.io/home-ecosystem/) and automatically updates the compatibility tables above.

## Honest Compatibility Boundary

This repository is a strict compatibility gate — it does **not** fabricate passes:

- Unsupported commands (such as full Bun/Node test-scheduler invocations or missing host APIs), timeouts, memory-limit kills (3072 MiB sampled process-tree RSS guard), and setup/install failures remain red and are never turned into passes.
- Module initialization and CLI `--help` are smoke checks, not upstream test-suite passes.
- Native Zig checks and not-applicable repositories are tracked separately and never count toward Home JS/TS runtime passes.
- Dependency installation stays frozen when a lockfile exists and never silently rewrites lockfiles.

## Triggering & Running Locally

### Automatic on Home version releases

`home-lang/home`'s [`.github/workflows/ecosystem.yml`](https://github.com/home-lang/home/blob/main/.github/workflows/ecosystem.yml) calls this repository's pinned reusable workflow automatically on every `v*` version release tag push (and supports manual `workflow_dispatch`).

### Manual dispatch

Run against the latest `home-lang/home` `main` or a specific 40-character Home commit SHA:

```sh
gh workflow run ecosystem.yml --repo home-lang/home-ecosystem \
  -f home_sha=FULL_40_CHARACTER_HOME_COMMIT -F reference=true
```

For focused triage on specific repositories:

```sh
gh workflow run ecosystem.yml --repo home-lang/home-ecosystem \
  -f repositories=stacksjs/stacks,stacksjs/stx,pantry-pm/pantry -F reference=true
```

### Local checks

```sh
# Run orchestration unit tests
python3 -m unittest discover -s tests -v

# Refresh tracked repository inventory
python3 scripts/discover.py --output inventory.json

# Refresh snapshot and regenerate README compatibility table
python3 scripts/site_data.py --offline
python3 scripts/update_readme.py --snapshot site/data/snapshot.json --readme README.md

# Build and test the STX dashboard
cd site && bun install --frozen-lockfile --ignore-scripts && bun test && bun run build
```

## Extending Coverage

Add owners or explicit repository exclusions with reasons in [`config.json`](config.json). After updating `.github/workflows/ecosystem.yml`, validate and push to `main`, then update the pinned immutable commit SHA in `home-lang/home/.github/workflows/ecosystem.yml`.
