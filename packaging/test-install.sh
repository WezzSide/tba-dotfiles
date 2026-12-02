#!/usr/bin/env bash
# Installs and removes the packages in dist/ inside a throwaway Ubuntu 24.04 container (the base of Zorin 18).
# It proves the maintainer scripts, dependencies and removal; it cannot prove the boot splash, GRUB or the
# login screen, which need a real boot. Keep only one version of each package in dist/ when running it.
#   packaging/test-install.sh [image]      default image: ubuntu:24.04
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd -P)
exec docker run --rm -v "$REPO/dist:/dist:ro" -v "$REPO/packaging:/ct:ro" "${1:-ubuntu:24.04}" /ct/test-install-inner.sh
