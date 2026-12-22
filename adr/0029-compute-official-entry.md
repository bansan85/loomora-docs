# ADR 0029: The compute parameters are stored in the official entry compute.json

- **Status**: accepted (owner decision, 2026-11-25)
- **Date**: 2026-11-25
- **Spike / requirement**: spec 002 (`.loomora` format: `specs/002-loomora-file-format/contracts/project-format.md`, `contracts/schemas/compute.schema.json`), FR-020 (extension entries); spec `specs/004-winui3-functional-ui` (in the main repository), FR-022, FR-034

> **The single `compute_path` amended by ADR 0046 (2026-12-22).** The compute parameters of a path belong to each String (`strings.<id>.compute`). The top-level `compute_path` member is removed, and no code reads it. The other points of this record are unchanged. The text below is kept as it was.

## Context

ADR 0025 stored the compute parameters in the extension entry `x-loomora/jobs.json`, so that the format would not change: no new byte-level rule, no new schema and no new checker rule (rejected alternative B of that record). The owner now authorises the change: the parameters are the product's own data, and an entry of the reserved product namespace must not depend on a reader's extension mechanism. A light project keeps the layouts and the images that the parameters point to, so the parameters are kept in a light project too.

The members, the closed token lists, the ranges and the validation rules are not changed here. They are those of ADR 0025, amended by ADR 0026 and ADR 0028. The contract gives them in one place, and the official JSON schema checks them.

## Decision

1. **Official entry.** The compute parameters are stored in one official entry, `compute.json`, at the root of the archive, in the `full` and the `light` profiles. It replaces the extension entry `x-loomora/jobs.json` of ADR 0025. Only the storage changes: the entry name and the profiles in which it is kept.
2. **Content and validation.** The content and the validation of `compute.json` are those of ADR 0025, 0026 and 0028 (members, closed token lists, ranges, pruning of dangling identifiers at validation, and the backward reading of ADR 0028 point 4: an absent new member takes the page default in the validated output). The contract states these rules in one short paragraph and does not copy the member lists.
3. **Official schema.** The JSON schema `specs/002-loomora-file-format/contracts/schemas/compute.schema.json` is official. It is built from the member lists of ADR 0025, 0026 and 0028, with the closed lists and the ranges of those records.
4. **Reserved namespace.** The namespace `x-loomora/` is reserved for the product: a writer MUST NOT use it for an entry other than the official entries of the contract. Third-party namespaces `x-<namespace>/` remain the extension mechanism of FR-020, unchanged. In a `light` export the rule that drops extension entries applies to third-party entries only; `compute.json` is kept.
5. **No version bump and no migration.** The format has not shipped (spec 002 `research.md`, the decision of format 1.0). The format stays `major 1, minor 0`, and no migration code is written for `x-loomora/jobs.json`.

## Rejected alternatives

- **Keep `x-loomora/jobs.json` as an extension entry (ADR 0025 as it was).** The product's own parameters would then depend on the extension mechanism of FR-020, and a reader that ignores `x-` entries would silently lose them.
- **Raise the format to 1.1.** Not needed: the format has not shipped, so a version change would only add a step that no file needs (decision 5).

## Consequences

- The contract (`project-format.md`, sections 2, 4.7 and 7) and the schema `compute.schema.json` describe the entry. The schema edits of ADR 0030 are in the same change.
- Files written by development builds with `x-loomora/jobs.json` are not migrated. Such an entry is then an unknown entry of a reserved namespace: it is kept and copied on rewrite, and its parameters are not read.
- The implementation (the writer of the entry, the `jobs` module and the C API that stores it, which refuses an entry name that is not `x-`) follows in a separate change. This record changes no code.
- ADR 0025, 0026 and 0028 keep their member rules. ADR 0025 is superseded for the storage; a status note in ADR 0026 and ADR 0028 points here.
