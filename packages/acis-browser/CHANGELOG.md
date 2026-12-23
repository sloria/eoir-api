# Changelog

## [3.10.3](https://github.com/sloria/eoir-api/compare/acis-browser-v3.10.2...acis-browser-v3.10.3) (2026-12-23)


### Bug Fixes

* prevent port usage leak by re-using the same tab and renderer ([#218](https://github.com/sloria/eoir-api/issues/218)) ([413ca43](https://github.com/sloria/eoir-api/commit/413ca431743cf3d0756f4248d4be826017c00dc1))

## [3.10.2](https://github.com/sloria/eoir-api/compare/acis-browser-v3.10.1...acis-browser-v3.10.2) (2026-12-21)


### Bug Fixes

* relaunch Chrome after an upstream error ([#212](https://github.com/sloria/eoir-api/issues/212)) ([7b8f354](https://github.com/sloria/eoir-api/commit/7b8f354bfc015eecf7a238078fa5bca544315432))

## [3.10.2](https://github.com/sloria/eoir-api/compare/acis-browser-v3.10.1...acis-browser-v3.10.2) (2026-12-21)


### Bug Fixes

* relaunch Chrome after an upstream error ([#212](https://github.com/sloria/eoir-api/issues/212)) ([7b8f354](https://github.com/sloria/eoir-api/commit/7b8f354bfc015eecf7a238078fa5bca544315432))

## [3.10.1](https://github.com/sloria/eoir-api/compare/acis-browser-v3.10.0...acis-browser-v3.10.1) (2026-12-18)


### Performance Improvements

* renew disclaimer for each pre-warmed page ([#203](https://github.com/sloria/eoir-api/issues/203)) ([cf42d64](https://github.com/sloria/eoir-api/commit/cf42d6432e883fd9396e81c691f0e716935eec99))

## [3.10.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.9.0...acis-browser-v3.10.0) (2026-12-08)


### Features

* improve hit rates by dropping clearance cookie ([#172](https://github.com/sloria/eoir-api/issues/172)) ([e62d4f6](https://github.com/sloria/eoir-api/commit/e62d4f6a50455d25f6202ad8a102ed3d18dc278b))

## [3.9.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.8.3...acis-browser-v3.9.0) (2026-11-23)


### Features

* rename AcisBrowser/AcisError to ACISBrowser/ACISError ([0a992f1](https://github.com/sloria/eoir-api/commit/0a992f15b76b7bb9329846644d0f001a3f2d8d83))


## [3.8.3](https://github.com/sloria/eoir-api/compare/acis-browser-v3.8.2...acis-browser-v3.8.3) (2026-11-20)


### Performance Improvements

* remove unnecessary warm page cap ([#107](https://github.com/sloria/eoir-api/issues/107)) ([83070a6](https://github.com/sloria/eoir-api/commit/83070a6c9e3572e55d56219e573ba8a38d4d2f85))

## [3.8.2](https://github.com/sloria/eoir-api/compare/acis-browser-v3.8.1...acis-browser-v3.8.2) (2026-11-19)


### Performance Improvements

* pre-warm pages and intercept case requests (experimental, opt in) ([527f99f](https://github.com/sloria/eoir-api/commit/527f99f5b5cf9321d913f6880c2bd3fef2e0e65e))
* skip modal wait when possible ([#104](https://github.com/sloria/eoir-api/issues/104)) ([124eff8](https://github.com/sloria/eoir-api/commit/124eff8e0aa0667f55fe3b25d7a8e4b9b5dc9b2b))

## [3.8.1](https://github.com/sloria/eoir-api/compare/acis-browser-v3.8.0...acis-browser-v3.8.1) (2026-11-15)


### Bug Fixes

* prevent on-disk caching within browser profiles ([#100](https://github.com/sloria/eoir-api/issues/100)) ([39a8f8b](https://github.com/sloria/eoir-api/commit/39a8f8b362c8ccf55243fa0add5627689c59a7b2))

## [3.8.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.7.0...acis-browser-v3.8.0) (2026-11-15)


### Features

* **acis-browser:** purge local storage etc ([#98](https://github.com/sloria/eoir-api/issues/98)) ([dfe1cd7](https://github.com/sloria/eoir-api/commit/dfe1cd7f39a21a5b684b5ce71f6ca3a33b3afb13))

## [3.7.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.6.0...acis-browser-v3.7.0) (2026-11-09)


### Features

* remove nat code from logs ([#86](https://github.com/sloria/eoir-api/issues/86)) ([19ec252](https://github.com/sloria/eoir-api/commit/19ec2520b85e2047ac868c3dddffe490cd31b06b))

## [3.6.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.5.0...acis-browser-v3.6.0) (2026-11-09)


### Features

* don't store A-numbers (even redacted); send x-request-id ([#83](https://github.com/sloria/eoir-api/issues/83)) ([e19e88d](https://github.com/sloria/eoir-api/commit/e19e88dc2ce0069d4dd6182335e279f2cabc46d1))

## [3.5.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.4.0...acis-browser-v3.5.0) (2026-11-07)


### Features

* improve error handling and messages ([#69](https://github.com/sloria/eoir-api/issues/69)) ([655a025](https://github.com/sloria/eoir-api/commit/655a025031ddf98b737cabaa5a5554426735a3d6))

## [3.4.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.3.0...acis-browser-v3.4.0) (2026-11-04)


### Features

* **acis-browser:** return error early when captcha is encountered ([#63](https://github.com/sloria/eoir-api/issues/63)) ([e5a5f20](https://github.com/sloria/eoir-api/commit/e5a5f20ad7cc91f852b07099be0e62c423833d31))

## [3.3.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.2.0...acis-browser-v3.3.0) (2026-10-29)


### Features

* **acis-browser:** add AcisBrowser.is_running ([#58](https://github.com/sloria/eoir-api/issues/58)) ([84888fe](https://github.com/sloria/eoir-api/commit/84888fe2c5af7b900c3470c43054607bb7c17637))

## [3.2.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.1.1...acis-browser-v3.2.0) (2026-10-29)


### Features

* **acis-browser:** allow passing a proxy to AcisBrowser ([#54](https://github.com/sloria/eoir-api/issues/54)) ([0bd2d19](https://github.com/sloria/eoir-api/commit/0bd2d19207356f109fe3dcf5821bf3693b09cef8))

## [3.1.1](https://github.com/sloria/eoir-api/compare/acis-browser-v3.1.0...acis-browser-v3.1.1) (2026-09-22)


### Bug Fixes

* **acis-browser:** handle slow networks by waiting for app hydration and hCaptcha load ([#37](https://github.com/sloria/eoir-api/issues/37)) ([6ddbe33](https://github.com/sloria/eoir-api/commit/6ddbe331e9a87adb768f78a28b32669eda20e340))

## [3.1.0](https://github.com/sloria/eoir-api/compare/acis-browser-v3.0.1...acis-browser-v3.1.0) (2026-09-16)


### Features

* **acis-browser:** default lookup_attempts to 1 ([#31](https://github.com/sloria/eoir-api/issues/31)) ([430da0f](https://github.com/sloria/eoir-api/commit/430da0f943924cb2b0f0700fb60c67187fc61727))

## [3.0.1](https://github.com/sloria/eoir-api/compare/acis-browser-v3.0.0...acis-browser-v3.0.1) (2026-09-15)


### Bug Fixes

* **acis-browser:** recover from dead driver subprocess ([#28](https://github.com/sloria/eoir-api/issues/28)) ([ade421a](https://github.com/sloria/eoir-api/commit/ade421a7f30125164cee3501a0d0c4ddaeae5662))

## [3.0.0](https://github.com/sloria/eoir-api/compare/acis-browser-v2.0.0...acis-browser-v3.0.0) (2026-09-08)


### ⚠ BREAKING CHANGES

* **acis-browser:** `AcisBrowser.idle_timeout` and `close_if_idle()` are removed. Callers decide when to close using `last_used`  `close()` now waits for an in-progress lookup.

### Refactors

* **acis-browser:** move idle handling to callers ([#24](https://github.com/sloria/eoir-api/issues/24)) ([aa86d75](https://github.com/sloria/eoir-api/commit/aa86d753b76743f3f710b39b3e5c8f907a58454c))

## [2.0.0](https://github.com/sloria/eoir-api/compare/acis-browser-v1.0.0...acis-browser-v2.0.0) (2026-09-05)


### ⚠ BREAKING CHANGES

* **acis-browser:** normalize_a_number, redact, Nationality, get_by_code, resolve, InvalidANumberError, and UnknownNationalityError moved to acis-core.

### Features

* **acis-browser:** import reference data from acis-core ([4deced1](https://github.com/sloria/eoir-api/commit/4deced122072b4abdad62981e294b323df530539))

## 1.0.0 (2026-09-05)


### Refactors

* factor out acis-browser into its own package ([#17](https://github.com/sloria/eoir-api/issues/17)) ([01c30f0](https://github.com/sloria/eoir-api/commit/01c30f01ccd9553331f00fdd2cbc72c8a2126fed))
