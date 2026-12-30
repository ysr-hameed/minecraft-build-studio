#!/bin/sh
set -eu
version=83ca01d3558818ee2704928ede362327c72506c0
game="$HOME/.minetest/games/mineclonia"
mkdir -p "$game"
git -C "$game" init -q
git -C "$game" remote add origin https://github.com/mineclonia-mirror/mineclonia.git
git -C "$game" config remote.origin.promisor true
git -C "$game" config remote.origin.partialclonefilter blob:none
git -C "$game" fetch --depth=1 --filter=blob:none origin "$version"
git -C "$game" sparse-checkout set --no-cone '/*' '!**/music/' '!**/*music*.ogg' '!**/mcl_jukebox/sounds/' '!**/mcl_music/sounds/'
git -C "$game" checkout -q --detach "$version"
test "$(git -C "$game" rev-parse HEAD)" = "$version"
cat "$game/game.conf"
/usr/games/luanti --version
