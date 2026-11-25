# ADR 0030: Format corrections decided for spec 004

- **Status**: accepted (owner decision, 2026-11-25)
- **Date**: 2026-11-25
- **Spike / requirement**: spec 002 (`.loomora` format), the format review of 2026-11-17 (`validation/bug-reports/format-review-2026-11-17.md`); spec `specs/004-winui3-functional-ui` (in the main repository), which uses the format

## Context

The format review of 2026-11-17 (`validation/bug-reports/format-review-2026-11-17.md`) was followed by the owner's decisions on the format text and its schemas. Some of them fix a rule that the contract and the schemas state too loosely: an identifier at the top of the range, the minimum size of a mesh, the length of a name in bytes, and the presence of an image source in a full project. The format has not shipped, so the corrections change the contract and the schemas in place (ADR 0029, decision 5: no version bump, no migration).

## Decision

1. **Identifiers and the `next_id` counter.** The identifier 4294967295 is valid for every kind of item (`frame`, `layout`, `image`, `spool`, `result`). The `next_id` counter of the manifest is a 64-bit integer, with a minimum of 1 and a maximum of 4294967296, one past the largest identifier. The contract states it (sections 3 and 6); `manifest.schema.json` has the same bounds, with a description.
2. **Mesh size.** A mesh has at least 3 vertices and at least 1 triangle. The contract (section 4.2) and the schema state it. The `mesh` object is part of `frame.schema.json`; the format has no separate `mesh.schema.json`, so the rule is written there.
3. **Mesh source name.** `mesh.source.name` is at most 256 UTF-8 bytes. A JSON schema cannot count bytes: `frame.schema.json` carries `maxLength` 256, which counts characters and therefore accepts every name the reader accepts, and possibly more. The reader counts bytes and is authoritative.
4. **Image source.** An image has a `source` in a `full` project and none in a `light` project (section 4.4). The reader refuses a `full` project whose image has no `source`. `image.schema.json` keeps `source` optional, because an image entry does not know its profile; the description says so.
5. **Name limits in bytes.** Every limit on a name, a title, a label or a path of the format is a number of UTF-8 bytes, not characters (section 4 of the contract). The reader counts bytes and is authoritative; a schema `maxLength` counts characters and accepts every value the reader accepts. The requirements text that described `spools.json` and `nails.json` as "array of" items is corrected to the wrapper objects the contract uses (`{ "spools": [...] }`, `{ "nails": [...] }`).

## Rejected alternatives

- **Keep the identifiers below 4294967295.** The data model allows every unsigned 32-bit value; no reason to exclude one.
- **Count bytes in the schemas.** JSON Schema counts characters, and no standard keyword counts bytes. The schema stays a superset of the reader's rule, which is the reader's job to refuse.
- **Require `source` in every image schema.** The schema does not know the profile of the file, so a `light` image would be refused.

## Consequences

- The contract (`project-format.md`, sections 3, 4, 4.2, 4.4, 6 and 7) and the schemas `manifest.schema.json`, `frame.schema.json` and `image.schema.json` change with this record. The requirements text (section 9.1) is corrected in the main repository.
- The reader and the writer of spec 002, and the independent checker, implement the refusals (mesh size, byte counts, image source in a full project). That is a later change; this record changes no code and runs no test.
- Open point, not changed here: the item schemas accept the identifier 0 (`minimum: 0`), while the `next_id` counter starts at 1. Whether 0 is a valid item identifier is for the owner to decide.
