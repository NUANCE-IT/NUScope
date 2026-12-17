"""``nuscope`` command line.

    nuscope info <file | globus://collection/path>     what is in a file
    nuscope convert <in> <out.h5|.nxs|.zarr|.tif>      convert, keeping metadata and provenance, sealed
    nuscope provenance <file> [--prov-json out.json]   history of a NUScope file
    nuscope verify <files...>                          check seals, hash chains and signatures
    nuscope sign <files...> [--role ...]               add your signature to sealed files
    nuscope tag <files or folders...> [-r]             signed tag beside instrument files, which stay untouched
    nuscope cite <file> --title T [--draft]            DataCite metadata for a dataset DOI (linked to the
                                                       instrument DOI and the seal); --draft creates a draft DOI
    nuscope keys create "Name" [--orcid ...] | show | export <file> | trust <file.json> | untrust <fp> | list
                   (your EMDataBridge identity; same as `emdb identity ...`)
    nuscope crate <out folder> <files...> --title ...  RO-Crate package for a repository deposit
    nuscope formats                                    supported formats
    nuscope studio [folder] [--port 8770] [--open]     browser application
    nuscope app [folder]                               the same, in its own window
    nuscope globus setup <client-id> | login [collection...] | ls <collection> [path] | get <url> [dest]
                   | transfer <src-url> <dst-url> [--recursive]

Other NUScope modules add their own command groups through the
``nuscope.commands`` entry point (e.g. ``nuscope tomo ...`` from NUScope-TOMO).
"""
from __future__ import annotations

import argparse
import json
import sys
from importlib.metadata import entry_points
from pathlib import Path


def _plugins() -> dict:
    try:
        return {ep.name: ep for ep in entry_points(group="nuscope.commands")}
    except Exception:
        return {}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    plugins = _plugins()
    if argv and argv[0] in plugins:   # hand the rest of the line to the module
        return int(plugins[argv[0]].load()(argv[1:]) or 0)

    from . import __version__
    ap = argparse.ArgumentParser(prog="nuscope", description="NUScope: electron-microscopy data at NUANCE.")
    ap.add_argument("--version", action="version", version=f"NUScope {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info", help="describe a file")
    p.add_argument("source")
    p.add_argument("--json", action="store_true", help="print normalized metadata as JSON")
    p = sub.add_parser("convert", help="convert to .nxs / .zarr / .tif with provenance")
    p.add_argument("source")
    p.add_argument("dest")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--no-sign", action="store_true", help="seal without signing, even if you have a key")
    p = sub.add_parser("verify", help="check seals, hash chains and signatures")
    p.add_argument("files", nargs="+")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("tag", help="write a signed tag beside instrument files (they stay untouched)")
    p.add_argument("paths", nargs="+")
    p.add_argument("-r", "--recursive", action="store_true")
    p.add_argument("--role", default="facility", help="role of the signer")
    p.add_argument("--no-sign", action="store_true", help="hashes only, even if you have a key")
    p.add_argument("--overwrite", action="store_true", help="replace existing tags")
    p = sub.add_parser("sign", help="add your signature to sealed NUScope files")
    p.add_argument("files", nargs="+")
    p.add_argument("--role", default="co-signer", help="e.g. author, co-signer, facility, reviewer")
    p = sub.add_parser("cite", help="DataCite dataset-DOI metadata for a sealed file (--draft to register)")
    p.add_argument("file")
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--url", help="landing page the DOI resolves to")
    p.add_argument("--out", help="write the DataCite JSON here")
    p.add_argument("--draft", action="store_true", help="create a DRAFT DOI (DataCite credentials in .env)")
    k = sub.add_parser("keys", help="your signing key and the keys you trust")
    ks = k.add_subparsers(dest="kcmd", required=True)
    x = ks.add_parser("create", help="create your Ed25519 signing key")
    x.add_argument("name")
    x.add_argument("--orcid")
    x.add_argument("--overwrite", action="store_true")
    ks.add_parser("show", help="your public key and fingerprint")
    x = ks.add_parser("export", help="write your public key to share with others")
    x.add_argument("file")
    x = ks.add_parser("trust", help="trust a public key someone shared (.json)")
    x.add_argument("file")
    x = ks.add_parser("untrust", help="remove a key from your trusted list")
    x.add_argument("fingerprint")
    ks.add_parser("list", help="keys you trust")
    p = sub.add_parser("provenance", help="show the history of a NUScope file")
    p.add_argument("source")
    p.add_argument("--prov-json", help="also write W3C PROV-JSON here")
    p = sub.add_parser("crate", help="write an RO-Crate with data, metadata and provenance")
    p.add_argument("folder")
    p.add_argument("files", nargs="+")
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--author", action="append", default=[], help="'Name' or 'Name|https://orcid.org/...'")
    sub.add_parser("formats", help="list supported formats")
    p = sub.add_parser("studio", help="launch NUScope Studio in the browser")
    p.add_argument("folder", nargs="?", default=".")
    p.add_argument("--port", type=int, default=8770)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--open", action="store_true", help="open the browser")
    p = sub.add_parser("app", help="open NUScope Studio in its own window")
    p.add_argument("folder", nargs="?")
    g = sub.add_parser("globus", help="Globus: setup, login, list, download, transfer")
    gs = g.add_subparsers(dest="gcmd", required=True)
    x = gs.add_parser("setup", help="store the NUScope Globus client id")
    x.add_argument("client_id")
    x = gs.add_parser("login", help="log in to Globus (optionally for collections)")
    x.add_argument("collections", nargs="*")
    x = gs.add_parser("ls", help="list a collection directory")
    x.add_argument("collection")
    x.add_argument("path", nargs="?", default="/")
    x = gs.add_parser("get", help="download globus://collection/path")
    x.add_argument("url")
    x.add_argument("dest", nargs="?")
    x = gs.add_parser("transfer", help="managed transfer between collections")
    x.add_argument("src")
    x.add_argument("dst")
    x.add_argument("--recursive", action="store_true")
    x.add_argument("--wait", action="store_true")
    for name in plugins:
        sub.add_parser(name, help=f"{name} module (see: nuscope {name} --help)")
    a = ap.parse_args(argv)
    try:
        return _run(a)
    except FileNotFoundError as e:
        print(f"nuscope: file not found: {e.filename or e}", file=sys.stderr)
    except (FileExistsError, ValueError, ImportError, PermissionError) as e:
        print(f"nuscope: {e}", file=sys.stderr)
    except KeyboardInterrupt:
        print("nuscope: interrupted", file=sys.stderr)
    return 2


def _run(a) -> int:
    import nuscope as ns
    if a.cmd == "info":
        for d in ns.load_all(a.source):
            print(json.dumps(d.metadata, indent=2, default=str) if a.json else d.describe())
    elif a.cmd == "convert":
        out = ns.save(ns.load(a.source), a.dest, overwrite=a.overwrite, sign=False if a.no_sign else None)
        print(f"wrote {out}")
        print(ns.verify(out))
    elif a.cmd == "verify":
        bad = 0
        for f in a.files:
            r = ns.verify(f)
            bad += not r.ok
            print(json.dumps(r.to_dict(), indent=2) if a.json else f"{f}\n{r}\n")
        return 1 if bad else 0
    elif a.cmd == "tag":
        from .tag import tag_many
        res = tag_many(a.paths, recursive=a.recursive, role=a.role, overwrite=a.overwrite,
                       sign=False if a.no_sign else None)
        for r in res:
            if r.state != "skipped":
                print(f"{r.state:8s} {r.path}" + (f"  ({r.detail})" if r.detail else ""))
        count = {s: sum(r.state == s for r in res) for s in ("tagged", "skipped", "changed", "failed")}
        print(", ".join(f"{n} {s}" for s, n in count.items()))
        return 1 if count["changed"] or count["failed"] else 0
    elif a.cmd == "sign":
        for f in a.files:
            print(f"{f}\n{ns.integrity.cosign(f, role=a.role)}\n")
    elif a.cmd == "keys":
        return _keys(a)
    elif a.cmd == "cite":
        from . import datacite
        if a.draft:
            try:
                from dotenv import load_dotenv
                load_dotenv(Path.cwd() / ".env")
            except ImportError:
                pass
            doi = datacite.register_draft(a.file, title=a.title, description=a.description, url=a.url)
            print(f"draft DOI {doi}; recorded next to the seal of {a.file}")
        else:
            attrs = datacite.dataset_payload(a.file, title=a.title, description=a.description, url=a.url)
            text = json.dumps({"data": {"type": "dois", "attributes": attrs}}, indent=2)
            if a.out:
                Path(a.out).write_text(text)
                print(f"wrote {a.out}")
            else:
                print(text)
    elif a.cmd == "provenance":
        d = ns.load(a.source)
        print("\n".join(d.provenance.lineage()))
        if a.prov_json:
            Path(a.prov_json).write_text(json.dumps(d.provenance.to_prov_json(), indent=2))
            print(f"PROV-JSON → {a.prov_json}")
    elif a.cmd == "crate":
        from .crate import write_crate
        authors = [dict(zip(("name", "orcid"), s.split("|", 1))) for s in a.author]
        out = write_crate([ns.load(f) for f in a.files], a.folder, title=a.title, description=a.description,
                          authors=authors)
        print(f"RO-Crate → {out}")
    elif a.cmd == "studio":
        from .studio import serve
        serve(a.folder, host=a.host, port=a.port, open_browser=a.open)
    elif a.cmd == "app":
        from .app import main as app_main
        return app_main([a.folder] if a.folder else [])
    elif a.cmd == "formats":
        print("\n".join(ns.formats()))
    elif a.cmd == "globus":
        return _globus(a)
    return 0


def _keys(a) -> int:
    from . import integrity as ni
    if a.kcmd == "create":
        from EMDataBridge import identity
        k = ni.create_key(a.name, orcid=a.orcid, overwrite=a.overwrite)
        print(f"created key {k.fingerprint} for {k}\nprivate key: {identity.key_dir() / identity.KEY_FILE} (keep it safe)"
              "\nshare your public key with: nuscope keys export me.json")
    elif a.kcmd in ("show", "export"):
        k = ni.my_key()
        if k is None:
            print('no key yet; create one with: nuscope keys create "Your Name"')
            return 1
        if a.kcmd == "export":
            Path(a.file).write_text(json.dumps(k.to_dict(), indent=2))
            print(f"wrote {a.file}")
        else:
            print(f"{k.name}{f' ({k.orcid})' if k.orcid else ''}\nfingerprint {k.fingerprint}\npublic key  {k.public_key}")
    elif a.kcmd == "trust":
        print(f"trusted {ni.trust(a.file)}")
    elif a.kcmd == "untrust":
        print("removed" if ni.untrust(a.fingerprint) else "not in your trusted list")
    elif a.kcmd == "list":
        for fp, k in ni.trusted().items():
            print(f"{fp}  {k['name']}{'  ' + k['orcid'] if k.get('orcid') else ''}")
    return 0


def _globus(a) -> int:
    from .globus import CONFIG, GlobusSession, parse_url
    if a.gcmd == "setup":
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        cfg = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
        cfg["globus_client_id"] = a.client_id
        CONFIG.write_text(json.dumps(cfg, indent=2))
        print(f"saved Globus client id to {CONFIG}")
        return 0
    s = GlobusSession()
    if a.gcmd == "login":
        s.login(*a.collections)
        print("logged in")
    elif a.gcmd == "ls":
        for f in s.ls(a.collection, a.path):
            print(f"{'d' if f.type == 'dir' else '-'} {f.size:>14,} {f.last_modified[:19]}  {f.name}")
    elif a.gcmd == "get":
        cid, path = parse_url(a.url)
        dest, digest, n = s.download(cid, path, a.dest or Path(path).name)
        print(f"{dest}  {n:,} bytes  sha256 {digest}")
    elif a.gcmd == "transfer":
        (sc, sp), (dc, dp) = parse_url(a.src), parse_url(a.dst)
        tid = s.transfer_to(sc, sp, dc, dp, recursive=a.recursive)
        print(f"task {tid}")
        if a.wait:
            print(json.dumps(s.wait(tid), indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
