#!/bin/bash
set -euo pipefail
git clone -q --branch baseline-305 https://github.com/SchulzCode/Y2Linux.git
git clone -q --depth 1 --branch baseline-305 https://github.com/SchulzCode/Y2Reborn.git
git -C Y2Reborn apply --check "$PWD/fixed-wifi-share-code.patch"
git -C Y2Reborn apply "$PWD/fixed-wifi-share-code.patch"
(cd Y2Reborn && rustup toolchain install 1.99.0 --profile minimal --target armv7-unknown-linux-gnueabihf -c rustfmt -c clippy)
