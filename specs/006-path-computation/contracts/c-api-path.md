# Contract: path computation C API (`loomora_path.h`)

The functions of this file are additive, `loomora_path_api_version` included. They follow the rules of the existing project API (spec 002, `contracts/c-api-project.md`): valid as C89 and C++98, `extern "C"`, `LOOMORA_API`, no C++ type or exception across the boundary, UTF-8 strings, caller-supplied buffers, negative error codes, opaque handles (ADR 0023). `LOOMORA_ABI_VERSION` stays 1. The header is included at the end of `loomora.h`, after `loomora_project.h`. A caller checks `loomora_path_api_version()` before use.

## Conventions specific to this API

- **Copy on create**: a job copies the project data it needs. The `loomora_project` handle can be closed after `loomora_path_job_create`.
- **Pull-based**: the caller advances the job; the backend starts no thread (research D8).
- **Thread use**: one thread at a time per job; read-only project handles may be shared (as in spec 002).
- **Progress and cancel**: `loomora_progress_fn` (spec 002). In `advance`, `cb(user, done, total)` is called after each line: `done` is the number of lines, `total` the line count. It is also called after each block of the admissibility preparation (research D6), with `done` 0 and `total` the line limit, so a stop is seen within one block (FR-007). A non-zero return cancels: the call returns `LOOMORA_ERR_CANCELLED`, the lines drawn stay (none when the stop comes during the preparation), and the job is `stopped`.
- **Target**: RGBA8, row-major, top row first, `4 × width × height` bytes (research D11).
- **Result object**: built by the backend (`loomora_path_job_result_json`): the length rounding and the JSON layout are not in the UI (constitution II).
- **Exceptions**: every entry point catches all C++ exceptions. `std::bad_alloc` maps to `LOOMORA_ERR_NO_MEMORY`; any other exception maps to `LOOMORA_ERR_INTERNAL`. No exception crosses the boundary.

## Error codes used

From spec 002 (`loomora_project.h`), no new codes: `LOOMORA_ERR_INVALID` (null pointer, invalid UTF-8), `LOOMORA_ERR_INVALID_ITEM` (a refused request, the message buffer holds the field name and the allowed range), `LOOMORA_ERR_NOT_FOUND` (unknown frame, layout, image, spool or nail), `LOOMORA_ERR_NO_MEMORY` (the fixed bytes of the canvas do not fit even at the lowest level, or a table of the run does not fit the budget at its step, see Memory budget), `LOOMORA_ERR_CANCELLED`, `LOOMORA_ERR_CAPACITY` (a buffer too small, the required size is returned), `LOOMORA_ERR_INTERNAL` (an unexpected exception, see Conventions).

## Version

```c
uint32_t loomora_path_api_version(void);   /* 2 */
```

## Opaque handle

```c
typedef struct loomora_path_job loomora_path_job;
```

## Request

The request JSON names a String with the member `string` (ADR 0046). The frame, layout, image, spools and the path parameters come from the String. A member that the request also gives must equal the String's, else the refusal names that member in its message. The earlier member `composition` is not read, so a request that names only it is refused for its missing `frame`. Without `string`, the request keeps its explicit `nails` list. For an anchored String, `start_nail` must be null.

## Estimate and validation

```c
/* Worst-case bytes of the job at one resolution level (0 standard, 1 high_quality, 2 low_memory), for the frame and
   the nails of the request: the layout nails, or the most an anchored String places. Returns the byte count (>= 0)
   or a negative error. Used before create. The formula is in data-model.md (Memory estimate). The nail term is the
   worst case, kept for API stability: the run charges only the tables it builds (Memory budget). */
int64_t loomora_path_canvas_bytes(const loomora_project *p, const char *request_json, int32_t level);

/* Checks the request against the project without building anything. Returns 0 when valid.
   On refusal returns LOOMORA_ERR_INVALID_ITEM and writes "<field>: <message>" to msg (cap bytes,
   NUL-terminated). After the project checks and the GPU check, `available_bytes` (the same meaning as in loomora_path_job_create)
   is compared with the fixed bytes of the canvas at the lowest level (2, low_memory): when they do not fit, returns
   LOOMORA_ERR_NO_MEMORY. Used on every change of the page to enable or disable Start computation. */
int32_t loomora_path_validate(const loomora_project *p, const char *request_json,
                              uint64_t available_bytes, char *msg, size_t cap);
```

## Job lifecycle

```c
/* Creates a job from the request and the target raster, applying to the target the image adjustments of compute.json (research D2). `available_bytes` is the memory the
   caller can give to the canvas (read from the system); the job uses the highest resolution level
   not above the requested one whose fixed bytes fit (research D9, Memory budget). On success *job is freed with
   loomora_path_job_free. */
int32_t loomora_path_job_create(const loomora_project *p, const char *request_json,
                                const uint8_t *target_rgba, uint32_t target_w, uint32_t target_h,
                                uint64_t available_bytes, loomora_path_job **job);

void loomora_path_job_free(loomora_path_job *job);

/* Runs at most max_lines lines (and loads the nails into the admissibility grid in bounded chunks first). Returns 0
   on success: the job is then in phase run (more work is possible) or finished (a stop condition
   was reached; the progress gives the reason). Returns LOOMORA_ERR_CANCELLED when cb asked to
   stop; the job is then stopped and its lines are kept. Advancing a finished or stopped job
   returns 0 and does nothing. */
int32_t loomora_path_job_advance(loomora_path_job *job, uint32_t max_lines,
                                 loomora_progress_fn cb, void *user);
```

**Memory budget.** `create` charges the fixed bytes of the canvas against `available_bytes`, and `validate` compares them with it. The run charges the rest against the same budget as it builds it: the nail grid of the admissibility, then the search tables and the candidate heaps. A charge that does not fit stops the job at that step: the lines and steps of the earlier calls stay, no further line is drawn, `advance` returns `LOOMORA_ERR_NO_MEMORY`, and the job records `memory: <step> does not fit the budget of <n> bytes, <m> bytes are charged`.

**Anchored placement (phase 0).** For an anchored String, the first `advance` calls of phase 0 place the nails before the admissibility table. The placement uses the rules of `images.<id>.anchored`, puts the nails inside the frame outline and outside its exclusion zones, and places at most `max_nails` nails (ADR 0046). The progress callback receives (placed nails, `max_nails`) during that step. Fewer than 2 nails placed fails the job: `advance` returns `LOOMORA_ERR_INVALID_ITEM`, and the job records `string: image <name>: <n> anchored nails placed, at least 2 are needed`. A stop during the placement ends the job in phase 3 with no nail.

## Progress and output

```c
typedef struct {
    uint32_t phase;        /* 0 prepare, 1 run, 2 finished, 3 stopped */
    uint32_t stop_reason;  /* 0 none, 1 line_limit, 2 length_limit, 3 error_threshold,
                              4 no_improvement, 5 user */
    uint64_t lines;        /* segment records added */
    double   length_mm;    /* string used: tangents plus arcs */
    double   error_percent;/* 100 * sqrt(E / E0) */
    uint32_t level;        /* resolution level used: 0 standard, 1 high_quality, 2 low_memory */
    uint32_t canvas_w, canvas_h;
    uint32_t reserved;
} loomora_path_progress;    /* fixed layout, 48 bytes */

int32_t loomora_path_job_progress(const loomora_path_job *job, loomora_path_progress *out);

/* Number of steps (lines + 1 when at least one line exists, else 0). */
int64_t loomora_path_job_step_count(const loomora_path_job *job);

/* The number of nails of the job (ADR 0046): the nails of the layout for fixed nails, the nails placed by
   the placement step for anchored nails, 0 before that step ends. LOOMORA_ERR_INVALID when job is NULL.
   Same thread use as loomora_path_job_progress. */
int64_t loomora_path_job_nail_count(const loomora_path_job *job);

/* Steps from `first`, at most `count`, into out (loomora_step of spec 002: first record type 1
   start, the others type 0 segment, rotation as the nail visit's). Returns the number written,
   or with out == NULL the number of steps available. */
int64_t loomora_path_job_read_steps(const loomora_path_job *job, uint64_t first, size_t count,
                                    loomora_step *out);

/* One string per pair of consecutive steps: segment i joins step i and step i + 1 (from 0, in the
   order of loomora_path_job_read_steps). The string is the tangent segment between the effective
   circles (radius R + e/2) of its two nails: point a lies on the circle of step i, point b on the
   circle of step i + 1, in mm, frame centre origin, X right, Y up. The segment is the straight tangent
   only. The arcs of the string around the nails are not part of it. During a run, the segments are
   those of the steps drawn so far. How a vector step with no admitted winding is drawn is open (ADR 0045).
   Returns the number of strings (steps - 1, or 0 without a step). With out == NULL returns that number.
   LOOMORA_ERR_CAPACITY when cap is below that number. LOOMORA_ERR_INVALID for a NULL job. */
typedef struct {
    double ax, ay;   /* point a, on the circle of step i */
    double bx, by;   /* point b, on the circle of step i + 1 */
} loomora_path_segment;    /* fixed layout, 32 bytes */

int64_t loomora_path_job_segments(const loomora_path_job *job, loomora_path_segment *out, size_t cap);

/* Drawings: the preview, the thumbnail and the canvas PNG draw the nails under the strings. A nail is an
   opaque disc of the nail radius, in colour #808080. Each canvas pixel has a below colour: the nail colour
   on a nail pixel, the support colour elsewhere. A string layer of opacity alpha (the opacity of the spool,
   ADR 0040) lets (1 - alpha) of what lies below through. A canvas pixel crossed by strings with transmittance T,
   the product of (1 - alpha) over the layers, has the colour T x below + (1 - T) x spool, where spool is the
   colour of the spool. An averaged pixel has the mean of below_i x T_i over its canvas pixels i, plus
   spool x (1 - mean of T_i). With no nail, below is the support colour everywhere, so the output is the
   layer model alone. */

/* Drawing of the sequence as RGBA8 on white, the longer side at most max_side pixels, for the
   page preview (at most 256 px). Each pixel is the mean of the job's canvas pixels it covers (the strings are
   drawn on the canvas, not stacked on the smaller pixel); a canvas no larger than max_side gives the drawing at its
   own size. The thumbnail PNG is built by `loomora_path_job_thumbnail_png`. With rgba == NULL returns the byte count needed
   and writes the size; otherwise fills rgba (cap bytes) and returns the byte count written, or LOOMORA_ERR_CAPACITY when cap is smaller than that count. */
int64_t loomora_path_job_preview(const loomora_path_job *job, uint32_t max_side,
                                 uint8_t *rgba, size_t cap, uint32_t *w, uint32_t *h);

/* The thumbnail of the drawing as a PNG encoded by the backend with zlib (research D10): averaged over the
   canvas as the preview is, drawn at 256 px, then 128 px, then 64 px, while the PNG is larger than 64 KiB. With buf == NULL returns the length needed;
   otherwise writes the PNG to buf (cap bytes) and returns its length, LOOMORA_ERR_CAPACITY when cap is too
   small, or LOOMORA_ERR_INVALID_ITEM when even the 64 px drawing is larger than 64 KiB. The same job gives the
   same bytes. */
int64_t loomora_path_job_thumbnail_png(const loomora_path_job *job, uint8_t *buf, size_t cap);

/* The drawing at the computation size: the canvas of the job at its resolution level (canvas_w by canvas_h
   pixels of the progress, 1, 2 or 0.5 px per string), as a PNG encoded by the backend with zlib, with the same
   layer model as the preview. With buf == NULL returns the length needed; LOOMORA_ERR_CAPACITY when cap is too
   small; LOOMORA_ERR_INVALID for a NULL job. The same job gives the same bytes. */
int64_t loomora_path_job_canvas_png(const loomora_path_job *job, uint8_t *buf, size_t cap);

/* The settings object of research D14, as UTF-8 JSON, NUL-terminated. Returns the length without
   the NUL. With buf == NULL returns the length needed; LOOMORA_ERR_CAPACITY when cap is too small. */
int64_t loomora_path_job_settings(const loomora_path_job *job, char *buf, size_t cap);

/* The result object of the computation (data-model "Result object"), as UTF-8 JSON,
   NUL-terminated: name, created_at, frame, images, spools (with length_mm = the length
   used, rounded up to the millimetre by the backend), levels false, then `layout` (fixed nails) or `nails`
   (the nails of an anchored run, in the element form of a layout nails.json, with no `layout`), and `string`,
   the snapshot of the String when the job named one (ADR 0046). `name` and `created_at`
   (ISO 8601 UTC) are supplied by the caller; an empty name, or one longer than 256 bytes, returns `LOOMORA_ERR_INVALID_ITEM` and writes "name: <reason>" to msg (msg_cap bytes, NUL-terminated; msg may be NULL, in which case nothing is written). Returns the length without the NUL. With buf == NULL
   returns the length needed; LOOMORA_ERR_CAPACITY when cap is too small. */
int64_t loomora_path_job_result_json(const loomora_path_job *job, const char *name,
                                     const char *created_at, char *buf, size_t cap,
                                     char *msg, size_t msg_cap);
```

## Ordering and determinism guarantees (tested)

- The same request and target give the same steps, byte for byte, in every run on the same platform and toolchain (research D3).
- The same steps across the floor toolchains of the plan (tasks T026 to T032 and T082) are checked; a difference is reported to the owner, not hidden.
- `advance(1)` repeated N times gives the same job as `advance(N)` (research D8).
- The lazy selection gives the same steps as a full scan (research D7); this is a test, not an option.
- The error decreases at every accepted line (SC-005), checked per line in the vector tests.

## Stability

Functions and structs are additive. The progress struct and `loomora_path_job_progress` layout are fixed by this contract; a change needs a new function, not an edit (ADR 0023).
