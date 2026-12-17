# Changelog

## [2.0.0](https://github.com/sloria/eoir-api/compare/eoir-api-client-v1.3.0...eoir-api-client-v2.0.0) (2026-12-17)


### ⚠ BREAKING CHANGES

* remove response cache ([#201](https://github.com/sloria/eoir-api/issues/201))

### Features

* add per-tenant rate limiting ([#189](https://github.com/sloria/eoir-api/issues/189)) ([54f3b9b](https://github.com/sloria/eoir-api/commit/54f3b9b9bffa07623751d4ee3c644d214bdfe4cb))
* remove response cache ([#201](https://github.com/sloria/eoir-api/issues/201)) ([866b4c1](https://github.com/sloria/eoir-api/commit/866b4c180cd327af146d160a73a46c5b579cb2b0))

## [1.3.0](https://github.com/sloria/eoir-api/compare/eoir-api-client-v1.2.0...eoir-api-client-v1.3.0) (2026-12-12)


### Features

* **eoir-api-client:** raise NationalityMismatchError when nationality is incorrect ([#186](https://github.com/sloria/eoir-api/issues/186)) ([961f606](https://github.com/sloria/eoir-api/commit/961f6062447d0dc2168cd067acd07024f571d42b))


### Documentation

* remove duplicate return ([#166](https://github.com/sloria/eoir-api/issues/166)) ([7430c56](https://github.com/sloria/eoir-api/commit/7430c56514878b6356e612ff2c8468337c69aad4))

## [1.2.0](https://github.com/sloria/eoir-api/compare/eoir-api-client-v1.1.0...eoir-api-client-v1.2.0) (2026-11-27)


### Features

* **eoir-api-client:** expose error code ([df29bca](https://github.com/sloria/eoir-api/commit/df29bcafadbe206c1dd5cbb5d3fd49a7670ad4d0))

## [1.1.0](https://github.com/sloria/eoir-api/compare/eoir-api-client-v1.0.0...eoir-api-client-v1.1.0) (2026-11-27)


### Features

* **eoir-api-client:** send user agent with version ([52ead88](https://github.com/sloria/eoir-api/commit/52ead887e526fa783b8ff78a87a9a1f197a830b5))


### Bug Fixes

* **eoir-api-client:** give timeouts a NetworkError message ([18f62f4](https://github.com/sloria/eoir-api/commit/18f62f44e004a80544e03d2c60e703e1b7f29ec7))
* **eoir-api-client:** only wrap transport errors as NetworkError ([96e69d0](https://github.com/sloria/eoir-api/commit/96e69d01c8a22f8ca1fe12a48c77d55ba64413ea))
* **eoir-api-client:** raise RetryLaterError for quota_exceeded without rate-limit headers ([fe73b64](https://github.com/sloria/eoir-api/commit/fe73b64bcb358f47eac114bbdaebdc2a202d9f79))

## 1.0.0 (2026-11-23)


### Features

* add eoir-api-client ([#131](https://github.com/sloria/eoir-api/issues/131)) ([ec982ed](https://github.com/sloria/eoir-api/commit/ec982ede05ef90e4838c3602784202f5d7ed01d1))
