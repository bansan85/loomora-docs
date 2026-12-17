# ADR 0040: Compute path opacity taken from the spool

- **Status**: accepted (owner decision, 2026-12-04; amends decision 1 of ADR 0039)
- **Date**: 2026-12-04
- **Spike / requirement**: spec `specs/006-path-computation` (in the main repository); amends ADR 0039, decision 1 (the transparency of a job and its range in the request)

## Context

Each Compute path job has its own transparency, `compute_path.transparency`. It defaults to the opacity of the spool. The Compute path page shows it as "Opacity" in its Spools section, and the Spools page no longer has it. Two fields hold one physical property.

## Decision

1. **Opacity.** The opacity of a string is the spool's. 1 is 100 % opaque, 0 is 100 % transparent. The range of the spool's opacity stays from 0.001 to 1.
2. **Job.** A Compute path job takes the spool's opacity. The Compute path has no transparency of its own.
3. **File and request.** `compute_path` has no transparency member, and the path request has none.
4. **Result.** The job result reports the value as `opacity`.
5. **Terms.** The user-facing term is "Opacity" everywhere. "Transparency" stays only as the symbol `a` of the layer model: a layer multiplies the transmittance by `1 - a`, so `a = 1` is opaque (ADR 0039). The symbol `a` is the spool's opacity.

## Consequences

- A job takes the spool's opacity. A value of `compute_path.transparency` set in an older file for a Compute page is not used any more.
- An older `compute.json` that still holds `compute_path.transparency` keeps it as an unknown member. It is never read.
- The official schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` no longer lists `transparency` as a required member of `compute_path`, and no longer defines it.
- The layer model keeps its symbol `a` and its names.

## Open point

The bound of the opacity is not settled. An opacity of 1 (fully opaque) gives a job with no string ("No string can be drawn") in the reference project. The bound is to be measured, then decided in a later ADR.

## Amendment (2026-12-17): default opacity and thickness of a new spool

A new spool starts with an opacity of 0.1 and a string thickness (`diameter_mm`) of 0.1 mm. Before this amendment, a new spool started with an opacity of 0.4 and a thickness of 0.3 mm. A spool already in a project keeps its stored values. The core default opacity of a spool saved without an opacity member is 0.1 too (it was 0.4), set in `core/src/format/model/spool.hpp`. Decision 1 (the range of the opacity) is unchanged.
