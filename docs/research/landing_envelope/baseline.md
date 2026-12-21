# R0 baseline and inputs

[Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35) extends the sampled domain. Development started in a separate worktree at main `6bf5220925967be8b9a7255359d9a392106f1896` (H075, scientific endpoint H058). The dependency [#34](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34) remains under review. Its H076 manuscript at `69ef222737423fbd46cee9e8a9b8d4e96c9fd114` includes H073 numerical work. The original English PDF has SHA-256 `4d4a5d8c3adaa066c9e15a88d3f7d8e9291d36b7fc73983f278b48aa97c327d7`. The 15-page text and six-page supplement matched their local and portable builds. The historical table_vi archive points to the H076 mixed-arrival table, originally Table VI then Table V.

The H076 draft and [H025 equations](../../dynamics/README.md) agree on contact and preload conventions. This study uses the longitudinal invariant subspace of the four-leg equations for symmetric level, zero-roll inputs. Unlike the instantaneous-cutoff pilot, thrust can decay after actual contact. Unlike a prescribed pure heave experiment, a pitched input allows two initially distinct longitudinal contact groups. The [requirements](../../REQUIREMENTS.md) still call for force, acceleration and deformation. Motion at a mount is not incident wave height or track elevation.

Python 3.9.6, Apple clang 21.0.0 arm64, TeX Live 2026. See the [protocol](protocol.md) and [legacy checks](legacy.md). Pinned input SHA-256 values follow.

```
81f17b05dd5e0f23fc0d2a6138f1d09e33934200484e766b63285795b4970e54  config/landing_envelope/anchors.json
bc7ab3c3b075c181b0042acea8ad90d569414bf7c3fd6619232ac04b58f4fb22  config/landing_envelope/design.json
2389dcf32d4a40217497479e643cefc422c57739b01e30ca4bece802fa447c24  config/landing_envelope/gates.json
4d45e1574fff57a36038b37ea5bb674fd2461e20580d02458302e358d037f988  config/rail_pilot/benchmark.json
34ec63758091972e412ed65f4f193a2599f65789d647da5547245ef4e145e328  config/ship_landing/regular.json
604e965ba031b4ea458b749d61fe9d26e4665ee521ef1de844a1997758bbe47e  docs/dynamics/check_carriers.py
```
