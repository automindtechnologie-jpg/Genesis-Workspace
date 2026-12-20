# Genesis Workspace · MCP proof of concept

This independent experimental branch starts at AppFlowy Cloud `c5bcfd33edd46ced4a9b4fdb7ddb3bbf8c0326da`. The upstream notices and AGPL terms remain in place. The original project is archived. Do not aim its deployment defaults at an existing installation.

## Scope

* Database creation reports the database identifier alongside the page identifier. Ordinary pages omit the optional field.
* Embedded views accept a document parent and a database from the same workspace. Check both write permissions before changing the database. Reject conflicting parent identifiers. Return the new view and database identifiers. Preserve the old empty response for a standard view creation.
* The connector adds the block referencing the view to the destination document. This is a separate write. A retry after a partial operation must inspect the destination first.
* Rows read through the batch endpoint now use the snapshot revision when checking for pending changes. This favors immediate readback over bulk throughput. Benchmark large databases before rollout.
* Field metadata includes the numeric type ID. Folder results include a child indicator. Favorite requests may omit the pin flag.
* The lab adapter serializes row-level `last_modified` as decimal seconds in a string. This avoids a floating-point value where the archived Rust deserializer requires an integer or a decimal string.
* `catalog.json` records 94 tool names. Implementation, operational credentials and instance data stay outside this public fork.

## Checks

From the repository root, run `python3 genesis/check_routes.py` with Python 3.10 or later for the 26 route signatures. This is a source check only.

With the private connector code and dependencies available on the Python import path, run `python3 genesis/check_catalog.py`. The script uses the in-process MCP transport, validates the advertised schemas, checks the workspace and request ID requirements, and asserts two authentication failures. It uses an in-memory journal and no AppFlowy account.

Compile the server with Rust 1.86, PostgreSQL development libraries, OpenSSL, Clang and protobuf tools including the development headers installed. Use `SQLX_OFFLINE=true CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --bin appflowy_cloud`. Run integration tests only in a disposable network with a fresh database, new credentials, object storage, cache and a synthetic user. The lab uses the public auth source at `43770901225d5fb6d2a262e62412e1c223ffd85c`. Never load a live database, shared object bucket or production token in this experiment.

A schema check cannot certify the behavior of a tool. Full integration, concurrency, desktop/mobile compatibility, access control, restore and migration tests are release prerequisites. No production migration is provided here.

## Disposable backend check

The example [compose.lab.yml](compose.lab.yml) reproduces the five backend services with no published ports. It includes a separate HTTP probe. The private MCP runner is outside this example. The compose file uses digests from the Linux x86-64 lab. Build dependencies and images before relying on network isolation at runtime.

From the root of a clean, disposable Linux checkout with Rust 1.86, Go 1.24 and a recent Docker Compose v2 installed, use a fresh directory for the lab. Cargo and Protobuf require a writable checkout. Keep all generated material outside Git.

```sh
set -eu
umask 077
work=$(mktemp -d)
cp genesis/check_backend.py genesis/compose.lab.yml "$work/"
mkdir "$work/toolchain"
SQLX_OFFLINE=true CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --bin appflowy_cloud -j 2
cp target/debug/appflowy_cloud "$work/toolchain/cloud"
cd "$work"
git clone https://github.com/AppFlowy-IO/auth.git auth
git -C auth checkout --detach 43770901225d5fb6d2a262e62412e1c223ffd85c
(cd auth && CGO_ENABLED=0 go build -buildvcs=false -mod=readonly -o ../toolchain/auth .)
export LAB_PASS=$(openssl rand -hex 24)
export LAB_JWT=$(openssl rand -hex 32)
project="genesis-lab-$(openssl rand -hex 6)"
lab() { docker compose -p "$project" -f compose.lab.yml "$@"; }
lab --profile check build probe
lab up -d pg redis minio gotrue
lab up -d cloud
lab ps
```

Once the services have started, run the probe from the same shell. It registers a new synthetic account and checks the original and extended APIs, including rejection of inconsistent view requests. The HTTP check runs independently of the private MCP tests.

```sh
lab --profile check run --no-deps --rm probe
```

To remove only this disposable project and its anonymous volumes, run `lab --profile check down -v` in that shell. Never pass a production project name, env file, host path or volume to this example.
