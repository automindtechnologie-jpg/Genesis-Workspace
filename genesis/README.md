# Genesis Workspace · MCP proof of concept

This independent experimental branch starts at AppFlowy Cloud `c5bcfd33edd46ced4a9b4fdb7ddb3bbf8c0326da`. The upstream notices and AGPL terms remain in place. The original project is archived. Do not aim its deployment defaults at an existing installation.

## Scope

* Database creation reports the database identifier alongside the page identifier. Ordinary pages omit the optional field.
* Embedded views accept a document parent and a database from the same workspace. Check both write permissions before changing the database. Reject conflicting parent identifiers. Return the new view and database identifiers. Preserve the old empty response for a standard view creation.
* The connector adds the block referencing the view to the destination document. This is a separate write. A retry after a partial operation must inspect the destination first.
* `catalog.json` records 94 tool names. Implementation, operational credentials and instance data stay outside this public fork.

## Checks

From the repository root, run `python3 genesis/check_routes.py` with Python 3.10 or later for the 26 route signatures. This is a source check only.

With the private connector code and dependencies available on the Python import path, run `python3 genesis/check_catalog.py`. The script uses the in-process MCP transport, validates the advertised schemas, checks the workspace and request ID requirements, and asserts two authentication failures. It uses an in-memory journal and no AppFlowy account.

Compile the server with Rust 1.86, PostgreSQL development libraries, OpenSSL, Clang and protobuf tools installed. Use `SQLX_OFFLINE=true CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --bin appflowy_cloud`. Run integration tests only in a disposable network with a fresh database, new credentials, object storage, cache and a synthetic user. The lab uses the public auth source at `43770901225d5fb6d2a262e62412e1c223ffd85c`. Never load a live database, shared object bucket or production token in this experiment.

A schema check cannot certify the behavior of a tool. Full integration, concurrency, desktop/mobile compatibility, access control, restore and migration tests are release prerequisites. No production migration is provided here.
