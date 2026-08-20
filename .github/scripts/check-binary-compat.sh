#!/usr/bin/env bash
# Verifies that every Minecraft version an anchor *claims* to support can actually
# resolve the Minecraft members its jar references.
#
# Each anchor compiles against one yarn version but declares a whole patch band in
# fabric.mod.json / gameVersions. Nothing in the build proves the untested patches
# are binary-compatible: a jar happily builds against 1.21.10 while 1.21.11 has
# deleted the method it calls, and the mod only dies at runtime (NoSuchMethodError).
#
# The check: remapped jars carry intermediary names (class_/method_/field_), and
# intermediary ids are stable across versions for the *same* logical member. So a
# member id that is absent from a version's intermediary mappings is a member that
# version does not have.
#
# Usage: .github/scripts/check-binary-compat.sh   (run after `./gradlew assemble`)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

MAVEN="https://maven.fabricmc.net/net/fabricmc/intermediary"
FAILED=0

# Downloads and caches one version's intermediary mappings. Prints the file path,
# or nothing when the version has no intermediary (Minecraft 26+ is unobfuscated).
mappings_for() {
    local ver="$1" dir="$WORK/mappings/$ver"
    if [ ! -f "$dir/mappings.tiny" ] && [ ! -f "$dir/.missing" ]; then
        mkdir -p "$dir"
        if curl -sfL "$MAVEN/$ver/intermediary-$ver-v2.jar" -o "$dir/im.jar"; then
            unzip -o -q -j "$dir/im.jar" mappings/mappings.tiny -d "$dir"
        else
            touch "$dir/.missing"
        fi
    fi
    [ -f "$dir/mappings.tiny" ] && echo "$dir/mappings.tiny"
}

for manifest in "$ROOT"/versions/*/build/compat-versions.txt; do
    [ -e "$manifest" ] || continue
    anchor="$(basename "$(dirname "$(dirname "$manifest")")")"
    jar="$(find "$ROOT/versions/$anchor/build/libs" -name "*+mc$anchor.jar" ! -name '*-sources.jar' | head -1)"
    if [ -z "$jar" ]; then
        echo "!! $anchor: no jar built - run ./gradlew assemble first" >&2
        FAILED=1
        continue
    fi

    # Every intermediary member id the jar's bytecode (and its mixin annotations)
    # references. -v also dumps the constant pool, which is where mixin @Inject
    # target descriptors live as plain strings.
    classes="$WORK/classes/$anchor"
    mkdir -p "$classes"
    unzip -o -q "$jar" -d "$classes"
    # An unobfuscated anchor has no intermediary names at all, so grep legitimately
    # finds nothing here; without the guard pipefail would abort the whole run.
    find "$classes" -name '*.class' -print0 \
        | xargs -0 javap -v -p 2>/dev/null \
        | grep -oE '\b(method|field)_[0-9]+\b' \
        | sort -u > "$WORK/refs-$anchor.txt" || true

    # Minecraft 26+ ships Mojang names, so there are no intermediary ids to diff.
    # Those anchors get the stronger check instead: resolve every referenced member,
    # by name and descriptor, in the real server jar of each claimed version.
    if [ ! -s "$WORK/refs-$anchor.txt" ]; then
        # shellcheck disable=SC2046
        python3 "$ROOT/.github/scripts/check_unobf_compat.py" "$jar" $(tr '\n' ' ' < "$manifest") || FAILED=1
        continue
    fi

    while read -r ver; do
        [ -n "$ver" ] || continue
        [ "$ver" = "$anchor" ] && continue   # the anchor compiles against this one
        tiny="$(mappings_for "$ver")"
        if [ -z "$tiny" ]; then
            echo "-- $anchor -> $ver: no intermediary published - skipped"
            continue
        fi
        # Member names are the last tab-separated column of an `m`/`f` mapping line.
        missing="$(grep -vxFf <(grep -oE '\b(method|field)_[0-9]+$' "$tiny" | sort -u) "$WORK/refs-$anchor.txt" || true)"
        if [ -n "$missing" ]; then
            echo "XX $anchor -> $ver: members missing from $ver:"
            echo "$missing" | sed 's/^/     /'
            FAILED=1
        else
            echo "ok $anchor -> $ver"
        fi
    done < "$manifest"
done

exit $FAILED
