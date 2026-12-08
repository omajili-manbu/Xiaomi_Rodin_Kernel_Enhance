#!/usr/bin/env python3
"""Pin SukiSU-Nova version info into the vendored drivers/kernelsu/Kbuild.

The kernel tree carries an in-tree copy of the SukiSU-Nova kernel module, so
the Kbuild must never query git/curl there: ../.git is the KERNEL tree, and a
network query at build time makes every local build slow and non-hermetic.
This script replaces the detection expressions with literals computed from the
released tag:

    KSU_VERSION   = VERSION_BASE + LOCAL_COUNT (+/-) VERSION_OFFSET
    VERSION_TAG   = <tag>
    version sha   = <sha8> of the SukiSU-Nova release commit

Both legacy (KSU_GITHUB_VER / GITHUB_COMMITS, - VERSION_OFFSET) and current
SukiSU-Nova main (KSU_RELEASE_VER / RELEASE_COMMITS, + VERSION_OFFSET) Kbuild
shapes are supported; the operator sign is read directly from KSU_VERSION.

The number printed in the release asset name is the formula value itself,
e.g. SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk. LOCAL_COUNT must stay in
the bare count domain (the Kbuild formula applies base/offset on top), so an
asset-name input is converted here via --count-is asset (default); pass
--count-is bare when the caller already resolved a rev-list count.

Any further upstream Kbuild restructure breaks the anchors and this script
exits non-zero so the calling workflow stops instead of shipping a broken pin.
"""
import argparse
import re
import sys

ap = argparse.ArgumentParser()
ap.add_argument('--kbuild', required=True)
ap.add_argument('--tag', required=True, help='release tag without v prefix, e.g. 3.0.0')
ap.add_argument('--count', required=True,
                help='asset-name value (default) or bare rev-list count, per --count-is')
ap.add_argument('--count-is', choices=('asset', 'bare'), default='asset',
                help='asset: release asset-name value (KSU_VERSION formula); '
                     'bare: rev-list count of the release tag')
ap.add_argument('--sha8', required=True)
ap.add_argument('--branch', default='main')
a = ap.parse_args()
# CI passes the release tag_name verbatim; it may carry the leading v that
# KSU_VERSION_FULL prepends itself, so normalize to the bare version.
a.tag = a.tag[1:] if a.tag.startswith("v") else a.tag

text = open(a.kbuild, encoding='utf-8').read()

# LOCAL_COUNT lives in the bare-count domain:
#   VERSION_BASE + bare (+/-) VERSION_OFFSET
# must equal the asset-name number the manager was built with, so convert here.
# Constants and operator sign are read from the Kbuild itself - no drift.
m_base = re.search(r"^VERSION_BASE[ \t]+:=[ \t]+([0-9]+)[ \t]*$", text, re.M)
m_off = re.search(r"^VERSION_OFFSET[ \t]+:=[ \t]+([0-9]+)[ \t]*$", text, re.M)
m_sign = re.search(
    r"^KSU_VERSION[ \t]*:=.*\$\(VERSION_BASE\)[ \t]+\+[ \t]+\$\(LOCAL_COUNT\)[ \t]+([+-])[ \t]+\$\(VERSION_OFFSET\)",
    text, re.M,
)
if not (m_base and m_off and m_sign):
    sys.exit("VERSION_BASE/VERSION_OFFSET/KSU_VERSION formula not found in Kbuild - refusing to pin blindly")
v_base, v_off = int(m_base.group(1)), int(m_off.group(1))
op = m_sign.group(1)
sign = 1 if op == "+" else -1
try:
    count_in = int(a.count)
except ValueError:
    sys.exit(f"non-numeric --count: {a.count!r}")
bare_count = count_in - v_base - sign * v_off if a.count_is == "asset" else count_in
if bare_count <= 0:
    sys.exit(f"bare count resolves to {bare_count} "
             f"(--count {count_in}, base {v_base}, {op} offset {v_off}, --count-is {a.count_is}) - nonsense pin")
formula_value = v_base + bare_count + sign * v_off

SUBS = [
    (r"^git_short_sha    = \$\(shell .*$",
     f"git_short_sha    = {a.sha8}"),
    (r"^git_branch       = \$\((?:if|shell) .*$",
     f"git_branch       = {a.branch}"),
    (r"^git_commit_count = \$\(shell .*$",
     f"git_commit_count = {bare_count}"),
    (r"^\$\(shell cd \$\(KSU_SRC\) 2>/dev/null && \[ -f \.\./\.git/shallow \].*$",
     "# vendored in-tree: no shallow fetch, no git query, no network query"),
    (r"^(KSU_(?:GITHUB|RELEASE)_VER[ \t]*:=)[ \t]*\$\(shell .*$",
     rf"\1 {a.tag}"),
    (r"^((?:GITHUB|RELEASE)_COMMITS[ \t]*:=)[ \t]*\$\(shell .*$",
     r"\1"),
]

for pat, repl in SUBS:
    text, n = re.subn(pat, repl, text, flags=re.M)
    if n != 1:
        sys.exit(f"anchor matched {n} times (expected 1): {pat}\n"
                 "Kbuild structure changed - refusing to pin blindly")

# Pin git_latest_tag when present (v3.0.0+ / main) so no fallback git probe remains.
text, _ = re.subn(
    r"^git_latest_tag   = \$\(shell .*$",
    f"git_latest_tag   = {a.tag}",
    text,
    flags=re.M,
)

marker = ("# Vendored as an in-tree copy of SukiSU-Nova v{tag} @ {sha8} "
          "(release tag v{tag}, rev-list count {bare}; asset-name value {formula}).\n"
          "# count = rev-list count of the release tag; the manager asset name carries the\n"
          "# formula value VERSION_BASE + count {op} VERSION_OFFSET (= {formula}),\n"
          "# never the bare count - pair against the formula, not the count line.\n"
          "# Do NOT restore the $(shell git/curl) probes below: this directory\n"
          "# lives inside the kernel git repository, so they would report the\n"
          "# kernel tree's sha/count and hit the network on every build.\n"
          "# {sha8}\n").format(tag=a.tag, sha8=a.sha8, bare=bare_count, op=op, formula=formula_value)
text = text.replace("GIT_BIN  := ", marker + "GIT_BIN  := ", 1)

open(a.kbuild, 'w', encoding='utf-8', newline='\n').write(text)
print(f"pinned: tag v{a.tag} rev-list count {bare_count} -> formula value {formula_value} "
      f"(input {count_in} as {a.count_is}, op {op}) sha {a.sha8} branch {a.branch}")
