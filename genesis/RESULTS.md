# Genesis Workspace · Synthetic MCP test record

The 20 December 2026 proof of concept used a debug build of the fork, a source build of GoTrue, PostgreSQL, Redis and MinIO. The runtime used a private internal Docker network with no host port bindings. Credentials, the private connector implementation, fixtures and raw logs are excluded from this repository.

## Observed checks

| Check | Result |
| --- | --- |
| Rust server build with Cargo.lock | Passed |
| HTTP route signatures in source | 26 of 26 |
| MCP tool schemas | 94 unique names matched [catalog.json](catalog.json) |
| Unauthenticated calls in the in-process test | 2 of 2 rejected |
| [HTTP compatibility probe](check_backend.py) | Passed, including standard and embedded views and three rejected inconsistent requests |
| MCP calls over loopback HTTP with synthetic records | 94 of 94 tools exercised successfully |
| Additional edge cases | 18 passed |

## Functional coverage

Each tool was called by an MCP client using a lab credential against the fork. The counts below are distinct tool names in each batch. Some assertions check the returned status or identifier. Others read data back or test a workflow across multiple calls.

| Batch | Passed | Examples |
| --- | ---: | --- |
| Base tools | 30 | Pages, blocks, favorites, trash, rows, upsert, filtered views and templates |
| Fields and views | 14 | Options, colors, sorting, grouping, filters, column visibility |
| Database operations | 13 | Bulk edits, CSV, duplication, relations and linked grid, board and calendar views |
| Documents | 14 | Markdown, PDF signature, checklists, tables, page trees and moves |
| Discovery and files | 11 | Local search, workspace structure, history, images and attachment download |
| Genesis workflows | 12 | Departments, employees, projects, client dashboards and master synchronization |

The additional scenarios include decimal CSV round trips, numeric database copies, finance synchronization after an edit, duplicate-key rejection, protection of embedded views and JPEG references.

## Repeatability

A repeat after restarting the backend encountered one 30-second timeout deleting a synthetic page from the trash. The batch stopped before checking the last template tool. Three additional cycles of moving, restoring and permanently removing newly created fixtures then passed, with state checked after every step. The original timeout remains unexplained. Check state before retrying a destructive operation.

Four more checks verified that the same request ID returned the same page, a changed payload for that ID was rejected, its original content remained unchanged, and another workspace ID was refused. These checks concern the Genesis extension and do not imply that all base operations are idempotent.

## Limits

The private runner is required to repeat the complete MCP suite. The public Compose template is provided for the backend check. It was validated with Compose config. The HTTP probe ran in the isolated runner alongside the five backend services. No live data was imported. No web, desktop or mobile client was certified. Concurrent editing, full authorization coverage, large datasets, persistence across full-stack restarts, restore and migration remain outside this result.
