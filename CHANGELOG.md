# Changelog

## [3.0.5](https://github.com/sloria/eoir-api/compare/eoir-api-v3.0.4...eoir-api-v3.0.5) (2027-01-02)


### Dependencies

* lock file maintenance ([#225](https://github.com/sloria/eoir-api/issues/225)) ([1b14451](https://github.com/sloria/eoir-api/commit/1b14451781283f0fef9c25c69b572791df6cd57d))
* update dependency sqlspec to v0.77.1 ([#224](https://github.com/sloria/eoir-api/issues/224)) ([9840ac0](https://github.com/sloria/eoir-api/commit/9840ac021866e4f4295889c1223b37f333313c2e))

## [3.0.4](https://github.com/sloria/eoir-api/compare/eoir-api-v3.0.3...eoir-api-v3.0.4) (2026-12-23)


### Bug Fixes

* pin the Scalar version loaded by the docs page ([#222](https://github.com/sloria/eoir-api/issues/222)) ([a9d1f9a](https://github.com/sloria/eoir-api/commit/a9d1f9ab525f465ec47657ed30a17a5db6029008))

## [3.0.3](https://github.com/sloria/eoir-api/compare/eoir-api-v3.0.2...eoir-api-v3.0.3) (2026-12-23)


### Bug Fixes

* prevent port usage leak by re-using the same tab and renderer ([#218](https://github.com/sloria/eoir-api/issues/218)) ([413ca43](https://github.com/sloria/eoir-api/commit/413ca431743cf3d0756f4248d4be826017c00dc1))


### Dependencies

* update dependency sqlspec to v0.76.2 ([#219](https://github.com/sloria/eoir-api/issues/219)) ([bf09443](https://github.com/sloria/eoir-api/commit/bf09443ba6b40d1a04f0b6e72a7cd78402388a41))

## [3.0.2](https://github.com/sloria/eoir-api/compare/eoir-api-v3.0.1...eoir-api-v3.0.2) (2026-12-21)


### Bug Fixes

* **acis-core:** report hearing changes on transfers and match ACIS motion outcomes ([#207](https://github.com/sloria/eoir-api/issues/207)) ([38331b2](https://github.com/sloria/eoir-api/commit/38331b27b0e3d9978291b28eba049f1068017dfb))
* relaunch Chrome after an upstream error ([#212](https://github.com/sloria/eoir-api/issues/212)) ([7b8f354](https://github.com/sloria/eoir-api/commit/7b8f354bfc015eecf7a238078fa5bca544315432))


### Dependencies

* lock file maintenance ([#215](https://github.com/sloria/eoir-api/issues/215)) ([ec9595f](https://github.com/sloria/eoir-api/commit/ec9595f4d9b36ab558693595cce9654a8e38947f))
* update dependency sqlspec to v0.76.0 ([#211](https://github.com/sloria/eoir-api/issues/211)) ([327c642](https://github.com/sloria/eoir-api/commit/327c642c00d979cbc6a2b088f92ed82289e4182e))
* update dependency sqlspec to v0.76.1 ([#214](https://github.com/sloria/eoir-api/issues/214)) ([4bf9a6a](https://github.com/sloria/eoir-api/commit/4bf9a6afe3b1996ca3f87fd3ffdece1e137fd467))

## [3.0.1](https://github.com/sloria/eoir-api/compare/eoir-api-v3.0.0...eoir-api-v3.0.1) (2026-12-18)


### Performance Improvements

* renew disclaimer for each pre-warmed page ([#203](https://github.com/sloria/eoir-api/issues/203)) ([cf42d64](https://github.com/sloria/eoir-api/commit/cf42d6432e883fd9396e81c691f0e716935eec99))

## [3.0.0](https://github.com/sloria/eoir-api/compare/eoir-api-v2.4.1...eoir-api-v3.0.0) (2026-12-17)


### ⚠ BREAKING CHANGES

* remove response cache ([#201](https://github.com/sloria/eoir-api/issues/201))

### Features

* remove response cache ([#201](https://github.com/sloria/eoir-api/issues/201)) ([866b4c1](https://github.com/sloria/eoir-api/commit/866b4c180cd327af146d160a73a46c5b579cb2b0))


### Bug Fixes

* pin python patch version ([#197](https://github.com/sloria/eoir-api/issues/197)) ([e3f77ab](https://github.com/sloria/eoir-api/commit/e3f77ab836a092e2a1777fb5017201f21cf82d8c))


### Dependencies

* update dependency sqlspec to v0.75.2 ([#199](https://github.com/sloria/eoir-api/issues/199)) ([584cf29](https://github.com/sloria/eoir-api/commit/584cf29bd224f3b310584664c65a53b69ddb6f9e))

## [2.4.1](https://github.com/sloria/eoir-api/compare/eoir-api-v2.4.0...eoir-api-v2.4.1) (2026-12-15)


### Bug Fixes

* log quotas ([#195](https://github.com/sloria/eoir-api/issues/195)) ([fef5439](https://github.com/sloria/eoir-api/commit/fef5439a6173772e629312df6866f33ee8243963))


### Dependencies

* lock file maintenance ([#193](https://github.com/sloria/eoir-api/issues/193)) ([2beea9c](https://github.com/sloria/eoir-api/commit/2beea9c0503b825088ed76ab3c59aa5894d541cf))
* update dependency sqlspec to v0.75.0 ([#192](https://github.com/sloria/eoir-api/issues/192)) ([44b9d58](https://github.com/sloria/eoir-api/commit/44b9d582e685a2a65054e3ba00c8bed23cfc2608))

## [2.4.0](https://github.com/sloria/eoir-api/compare/eoir-api-v2.3.3...eoir-api-v2.4.0) (2026-12-13)


### Features

* add per-tenant rate limiting ([#189](https://github.com/sloria/eoir-api/issues/189)) ([54f3b9b](https://github.com/sloria/eoir-api/commit/54f3b9b9bffa07623751d4ee3c644d214bdfe4cb))

## [2.3.3](https://github.com/sloria/eoir-api/compare/eoir-api-v2.3.2...eoir-api-v2.3.3) (2026-12-11)


### Bug Fixes

* **portal:** mute temporary errors rather than coloring them red ([#183](https://github.com/sloria/eoir-api/issues/183)) ([e270b66](https://github.com/sloria/eoir-api/commit/e270b6627772be468e5f517e4665ca02a00608e5))


### Dependencies

* update dependency sqlspec to v0.74.3 ([#182](https://github.com/sloria/eoir-api/issues/182)) ([d74bf16](https://github.com/sloria/eoir-api/commit/d74bf164d3c5774f4ac1b3408503b18541698007))

## [2.3.2](https://github.com/sloria/eoir-api/compare/eoir-api-v2.3.1...eoir-api-v2.3.2) (2026-12-09)


### Bug Fixes

* retry on the soonest-starting group not challenged lately ([#179](https://github.com/sloria/eoir-api/issues/179)) ([470eb23](https://github.com/sloria/eoir-api/commit/470eb231e8b4b8f53dbb9f7da53198497dc5afc9))

## [2.3.1](https://github.com/sloria/eoir-api/compare/eoir-api-v2.3.0...eoir-api-v2.3.1) (2026-12-09)


### Bug Fixes

* dispatch to the browser that can start soonest ([#177](https://github.com/sloria/eoir-api/issues/177)) ([a2c734c](https://github.com/sloria/eoir-api/commit/a2c734cc7498d53152836faa5f1d2b164f4fc627))

## [2.3.0](https://github.com/sloria/eoir-api/compare/eoir-api-v2.2.2...eoir-api-v2.3.0) (2026-12-08)


### Features

* improve hit rates by dropping clearance cookie ([#172](https://github.com/sloria/eoir-api/issues/172)) ([e62d4f6](https://github.com/sloria/eoir-api/commit/e62d4f6a50455d25f6202ad8a102ed3d18dc278b))

## [2.2.2](https://github.com/sloria/eoir-api/compare/eoir-api-v2.2.1...eoir-api-v2.2.2) (2026-12-05)


### Dependencies

* update dependency sqlspec to v0.74.2 ([#169](https://github.com/sloria/eoir-api/issues/169)) ([aac8d39](https://github.com/sloria/eoir-api/commit/aac8d39ef4655de2f261df1645cdc0038c21e49e))

## [2.2.1](https://github.com/sloria/eoir-api/compare/eoir-api-v2.2.0...eoir-api-v2.2.1) (2026-12-01)


### Dependencies

* lock file maintenance ([#161](https://github.com/sloria/eoir-api/issues/161)) ([2690580](https://github.com/sloria/eoir-api/commit/269058058c121929a2eae54e7150c2bb31b80dba))
* update dependency sqlspec to v0.74.1 ([#160](https://github.com/sloria/eoir-api/issues/160)) ([345adce](https://github.com/sloria/eoir-api/commit/345adcea0f0e58a22313d78a6ee8a0a704ed4272))

## [2.2.0](https://github.com/sloria/eoir-api/compare/eoir-api-v2.1.0...eoir-api-v2.2.0) (2026-11-28)


### Features

* per-browser interval and captcha_cooldown ([#155](https://github.com/sloria/eoir-api/issues/155)) ([231e09e](https://github.com/sloria/eoir-api/commit/231e09e538b09d6ebd7ca9dc7365b6bef9eda59c))

## [2.1.0](https://github.com/sloria/eoir-api/compare/eoir-api-v2.0.0...eoir-api-v2.1.0) (2026-11-27)


### Features

* **portal:** filter lookups by status ([9cae9d2](https://github.com/sloria/eoir-api/commit/9cae9d23f5513e3e28d9a3bb22a60690339be681))
* **portal:** record lookups rejected during captcha cooldown ([e870b10](https://github.com/sloria/eoir-api/commit/e870b109f433be90f101204a2285bd726a87bfed))
* **portal:** record rejected lookups ([ae44293](https://github.com/sloria/eoir-api/commit/ae442932f3a925ec0b73ba82f11cb04963ce6566))
* **portal:** show request id on lookups ([80c4989](https://github.com/sloria/eoir-api/commit/80c49890bc65847cbba4d3dd949fc1d2fb3add43))


### Bug Fixes

* **portal:** trim timestamp tooltip to seconds ([0949c45](https://github.com/sloria/eoir-api/commit/0949c45ae86bc1fd0316487fd58ae76ade6ef2b2))
* **portal:** wrap date filter labels with their inputs ([c103b1b](https://github.com/sloria/eoir-api/commit/c103b1bb44d3fa8d2b359885099f3e197c99a75c))

## [2.0.0](https://github.com/sloria/eoir-api/compare/eoir-api-v1.3.0...eoir-api-v2.0.0) (2026-11-27)


### ⚠ BREAKING CHANGES

* return errors as RFC 9457 problems with a code on 404s

### Features

* **eoir-api-client:** expose error code ([df29bca](https://github.com/sloria/eoir-api/commit/df29bcafadbe206c1dd5cbb5d3fd49a7670ad4d0))
* return errors as RFC 9457 problems with a code on 404s ([0c297d7](https://github.com/sloria/eoir-api/commit/0c297d7454846d27e636d6421dd6f94a68f97ef2))


### Bug Fixes

* evict cache on write to avoid memory leak ([79e48bc](https://github.com/sloria/eoir-api/commit/79e48bc6f244e9797495923651bfd16e1644125f))
* more config validation (duplicate tenants, out of bounds) ([b96e628](https://github.com/sloria/eoir-api/commit/b96e6282ed9ce3345a89d34f1b0cfab607351ca3))


### Documentation

* document errors ([05a4631](https://github.com/sloria/eoir-api/commit/05a46313f7421031a31450a1da4a369d32a9ac1e))

## [1.3.0](https://github.com/sloria/eoir-api/compare/eoir-api-v1.2.0...eoir-api-v1.3.0) (2026-11-26)


### Features

* add favicon ([#137](https://github.com/sloria/eoir-api/issues/137)) ([72ac21d](https://github.com/sloria/eoir-api/commit/72ac21da085dc0743048bc1317beedc7874e7afa))


### Dependencies

* lock file maintenance ([#141](https://github.com/sloria/eoir-api/issues/141)) ([6d29032](https://github.com/sloria/eoir-api/commit/6d29032da7bd6a9e6b021b1980c0ae049d5cecb5))

## [1.2.0](https://github.com/sloria/eoir-api/compare/eoir-api-v1.1.0...eoir-api-v1.2.0) (2026-11-24)


### Features

* add eoir-api-client ([#131](https://github.com/sloria/eoir-api/issues/131)) ([ec982ed](https://github.com/sloria/eoir-api/commit/ec982ede05ef90e4838c3602784202f5d7ed01d1))


### Documentation

* **api:** document official Python client ([#135](https://github.com/sloria/eoir-api/issues/135)) ([5e65425](https://github.com/sloria/eoir-api/commit/5e654258421efaccace1b3e631e356c06f2ff25f))

## [1.1.0](https://github.com/sloria/eoir-api/compare/eoir-api-v1.0.2...eoir-api-v1.1.0) (2026-11-23)


### Features

* rename AcisBrowser/AcisError to ACISBrowser/ACISError ([0a992f1](https://github.com/sloria/eoir-api/commit/0a992f15b76b7bb9329846644d0f001a3f2d8d83))

## [1.0.2](https://github.com/sloria/eoir-api/compare/eoir-api-v1.0.1...eoir-api-v1.0.2) (2026-11-21)


### Documentation

* **api:** document ACISPayload in the API ([e16d6aa](https://github.com/sloria/eoir-api/commit/e16d6aa720ebdd62a5ad2cf12c8dede7ae08c165))

## [1.0.1](https://github.com/sloria/eoir-api/compare/eoir-api-v1.0.0...eoir-api-v1.0.1) (2026-11-21)


### Documentation

* **api:** add additional OAI docs ([#113](https://github.com/sloria/eoir-api/issues/113)) ([45d1163](https://github.com/sloria/eoir-api/commit/45d1163651ada80d6c87ab150c5b7fee0a15c414))
