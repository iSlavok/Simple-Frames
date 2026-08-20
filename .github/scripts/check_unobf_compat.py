#!/usr/bin/env python3
"""Binary-compatibility check for the unobfuscated anchors (Minecraft 26+).

The yarn anchors are covered by comparing intermediary member ids across versions
(see check-binary-compat.sh). Minecraft 26+ ships Mojang names and has no
intermediary, so there is nothing to diff — and name-only matching would be too
weak anyway, since Mojang keeps a method's name while changing its parameters.

So this resolves the real thing: every Minecraft member the mod's bytecode calls is
looked up, by name *and* descriptor, in the actual server jar of every Minecraft
version the anchor claims to support.

Limitation: only real bytecode references are checked. Mixin targets live in
annotation strings and fail differently (a mixin apply error, not a
NoSuchMethodError), so they are out of scope here.

Usage: check_unobf_compat.py <mod.jar> <mc-version> [<mc-version> ...]
"""

import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
CACHE = Path.home() / ".cache" / "simple-frames-compat"

# Minecraft 26 is compiled for Java 25, so an older javap refuses to read the server
# jar and every member would look missing. Prefer JAVA_HOME (CI pins JDK 25 there).
JAVAP = str(Path(os.environ["JAVA_HOME"]) / "bin" / "javap") if os.environ.get("JAVA_HOME") else "javap"

# `// Method net/minecraft/world/item/ItemStack.shrink:(I)V` in javap -c output.
# Also matches InterfaceMethod and Field references.
REF = re.compile(
    r"//\s*(?:Interface)?(?:Method|Field)\s+(net/minecraft/[\w/$]+)\.([\w$<>]+):(\S+)"
)
# javap -p -s emits the signature line, then `descriptor: ...` on the next line.
DESCRIPTOR = re.compile(r"^\s*descriptor:\s*(\S+)")
DECLARATION = re.compile(r"^[\w\s]*\b(?:class|interface|enum|record)\s+([\w.$]+)")


def strip_generics(text: str) -> str:
    """Drops <...> so a wildcard or nested type argument cannot derail the parse."""
    out, depth = [], 0
    for char in text:
        if char == "<":
            depth += 1
        elif char == ">":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(char)
    return "".join(out)


def parse_declaration(line: str) -> tuple[str, list[str]] | None:
    """Returns (class name, direct supertypes) for a javap class-declaration line."""
    head = strip_generics(line).rstrip()
    if not head.endswith("{"):
        return None
    match = DECLARATION.match(head)
    if not match:
        return None
    parents: list[str] = []
    for keyword in ("extends", "implements"):
        marker = f" {keyword} "
        start = head.find(marker)
        if start < 0:
            continue
        segment = head[start + len(marker) : -1]
        for other in ("extends", "implements"):
            cut = segment.find(f" {other} ")
            if cut >= 0:
                segment = segment[:cut]
        parents += [p.strip() for p in segment.split(",") if p.strip()]
    return match.group(1), parents


def fetch(url: str, dest: Path) -> Path:
    # curl rather than urllib: CI images and dev machines reliably have a working CA
    # bundle wired into curl, while a stock python build may not.
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-sfL", url, "-o", str(dest)], check=True)
    return dest


def server_jar(version: str) -> Path | None:
    """Downloads a version's server jar, unwrapping the bundler if there is one."""
    out = CACHE / version / "server.jar"
    if out.exists():
        return out
    manifest = json.loads(fetch(MANIFEST, CACHE / "version_manifest_v2.json").read_text())
    entry = next((v for v in manifest["versions"] if v["id"] == version), None)
    if entry is None:
        return None
    meta = json.loads(fetch(entry["url"], CACHE / version / "meta.json").read_text())
    download = meta.get("downloads", {}).get("server")
    if download is None:
        return None
    bundler = fetch(download["url"], CACHE / version / "bundler.jar")
    with zipfile.ZipFile(bundler) as zf:
        inner = [n for n in zf.namelist() if re.fullmatch(r"META-INF/versions/.+/server-.+\.jar", n)]
        if inner:
            out.write_bytes(zf.read(inner[0]))
            return out
    bundler.rename(out)
    return out


def javap(classpath: Path, args: list[str], names: list[str]) -> str:
    if not names:
        return ""
    result = subprocess.run(
        [JAVAP, "-classpath", str(classpath), *args, *names],
        capture_output=True,
        text=True,
    )
    if "Unsupported class file version" in result.stderr:
        raise SystemExit(
            f"{JAVAP} is too old to read {classpath.name}. Point JAVA_HOME at the JDK "
            "matching the Minecraft version's Java level (25 for Minecraft 26+)."
        )
    # A class the version does not have at all makes javap complain and skip it; the
    # missing members it owns are reported by the caller from the empty index.
    return result.stdout


def mod_references(mod_jar: Path, work: Path) -> dict[str, set[tuple[str, str]]]:
    """Maps each referenced Minecraft class to the (name, descriptor) pairs used."""
    classes = work / "mod"
    with zipfile.ZipFile(mod_jar) as zf:
        zf.extractall(classes)
    files = [str(p) for p in classes.rglob("*.class")]
    dump = subprocess.run(
        [JAVAP, "-c", "-p", *files], capture_output=True, text=True
    ).stdout
    refs: dict[str, set[tuple[str, str]]] = {}
    for owner, member, descriptor in REF.findall(dump):
        refs.setdefault(owner.replace("/", "."), set()).add((member, descriptor))
    return refs


def members_of(jar: Path, wanted: set[str]) -> dict[str, set[tuple[str, str]]]:
    """Indexes (name, descriptor) per class, including everything it inherits."""
    declared: dict[str, set[tuple[str, str]]] = {}
    supers: dict[str, list[str]] = {}
    pending, seen = set(wanted), set()
    while pending:
        batch = sorted(pending)
        seen |= pending
        pending = set()
        current = None
        member = None
        for line in javap(jar, ["-p", "-s"], batch).splitlines():
            declaration = parse_declaration(line)
            if declaration:
                current, parents = declaration
                declared.setdefault(current, set())
                supers[current] = parents
                for parent in parents:
                    if parent.startswith("net.minecraft.") and parent not in seen:
                        pending.add(parent)
                member = None
                continue
            descriptor = DESCRIPTOR.match(line)
            if descriptor and current and member is not None:
                declared[current].add((member, descriptor.group(1)))
                member = None
            elif line.strip().endswith(";"):
                member = member_name(line, current)
    # Flatten the hierarchy so an inherited member counts as present.
    resolved: dict[str, set[tuple[str, str]]] = {}

    def flatten(name: str, stack: set[str]) -> set[tuple[str, str]]:
        if name in resolved:
            return resolved[name]
        if name in stack or name not in declared:
            return set()
        total = set(declared[name])
        for parent in supers.get(name, []):
            total |= flatten(parent, stack | {name})
        resolved[name] = total
        return total

    for name in declared:
        flatten(name, set())
    return resolved


def member_name(line: str, owner: str | None) -> str | None:
    """Pulls the member name out of a javap signature line."""
    text = line.strip().rstrip(";")
    if "(" in text:
        name = text.split("(")[0].split()[-1]
        # Constructors print as the fully qualified class name.
        return "<init>" if owner and name == owner else name
    parts = text.split()
    return parts[-1] if parts else None


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    mod_jar = Path(sys.argv[1])
    versions = sys.argv[2:]
    work = CACHE / "work" / mod_jar.stem
    refs = mod_references(mod_jar, work)
    if not refs:
        print(f"!! {mod_jar.name}: no Minecraft references found - check is not doing anything")
        return 1

    failed = 0
    for version in versions:
        jar = server_jar(version)
        if jar is None:
            print(f"!! {mod_jar.name} -> {version}: no server jar published - cannot verify")
            failed = 1
            continue
        index = members_of(jar, set(refs))
        missing = [
            f"{owner}.{name}{descriptor}"
            for owner, used in sorted(refs.items())
            for name, descriptor in sorted(used)
            if (name, descriptor) not in index.get(owner, set())
        ]
        if missing:
            print(f"XX {mod_jar.name} -> {version}: members missing from {version}:")
            for entry in missing:
                print(f"     {entry}")
            failed = 1
        else:
            print(f"ok {mod_jar.name} -> {version}")
    return failed


if __name__ == "__main__":
    sys.exit(main())
