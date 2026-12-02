#!/usr/bin/env bash
# Run as a regular user in a fresh output directory. The build consumes the
# verified artifacts and lock, independently from this networked step.
set -euo pipefail
if [[ $# -ne 1 || $EUID -eq 0 ]]; then
    echo "Usage as a regular user: $0 /path/to/new/vendor-directory" >&2
    exit 2
fi
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
mkdir -- "$1"
cd -- "$1"
fetch() { curl --fail --location --show-error --silent --max-time 300 --retry 2 "$1" --output "$2"; }

fetch https://api.github.com/repos/openai/codex/releases/latest codex-release.json
fetch https://api.github.com/repos/google-gemini/gemini-cli/releases/latest gemini-release.json
codex="$(jq -er '.assets[] | select(.name == "codex-package-x86_64-unknown-linux-musl.tar.gz").browser_download_url' codex-release.json)"
gemini="$(jq -er '.assets[] | select(.name == "gemini-cli-bundle.zip").browser_download_url' gemini-release.json)"
fetch "$codex" codex.tar.gz
fetch "$gemini" gemini.zip

claude_root=https://downloads.claude.ai/claude-code-releases
fetch "$claude_root/stable" claude-stable.txt
version="$(cat claude-stable.txt)"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
fetch "$claude_root/$version/manifest.json" claude-manifest.json
fetch "$claude_root/$version/manifest.json.sig" claude-manifest.json.sig
fetch https://downloads.claude.ai/keys/claude-code.asc claude-release-key.asc
fetch "$claude_root/$version/linux-x64/claude" claude-claude

fetch https://nodejs.org/dist/latest-v22.x/SHASUMS256.txt node-SHASUMS256.txt
node="$(awk '$2 ~ /^node-v22\.[0-9]+\.[0-9]+-linux-x64\.tar\.xz$/ {print $2}' node-SHASUMS256.txt)"
[[ "$node" =~ ^node-v22\.[0-9]+\.[0-9]+-linux-x64\.tar\.xz$ ]]
version="${node#node-}"
version="${version%-linux-x64.tar.xz}"
fetch "https://nodejs.org/dist/$version/$node" "$node"

python3 "$script_dir/vendor_lock.py" "$PWD" "$PWD/vendor-lock.json"
