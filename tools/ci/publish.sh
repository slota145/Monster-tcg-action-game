#!/usr/bin/env bash
# Publishes build/ (tools/build.sh) as the GitHub release "nightly": full installs, update packs, version.json.
# version.json goes last, so a game never sees a new build before its pack is there.
# Needs GH_TOKEN with contents: write (CI) and GITHUB_REPOSITORY.
set -euo pipefail

project="$(cd "$(dirname "$0")/../.." && pwd)"
out="$project/build"
tag="nightly"
read -r build commit version < <(python3 -c 'import json,sys; v=json.load(open(sys.argv[1])); print(v["build"], v["commit"], v["version"])' "$out/version.json")
notes="Najnowsza wersja testowa: $version, kompilacja $build (kod $commit).

- Android: pobierz \`game.apk\` na telefonie i zainstaluj. Kolejne wersje pobierzesz w menu gry przyciskiem „Aktualizuj”.
- Windows / Linux: pobierz i rozpakuj \`game-windows.zip\` albo \`game-linux.zip\`.

Pliki \`game-*.pck\` i \`version.json\` służą aktualizacjom w grze."

# GitHub sometimes answers with an error halfway, and then files are missing from the release: try again.
again() {
    for wait in 10 30 60 120; do
        "$@" && return 0
        echo "Failed, trying again in $wait s"
        sleep "$wait"
    done
    "$@"
}

if ! gh release view "$tag" --repo "$GITHUB_REPOSITORY" >/dev/null 2>&1; then
    gh release create "$tag" --repo "$GITHUB_REPOSITORY" --prerelease --title "Wersja testowa (nightly)" --notes "$notes"
fi
again gh release upload "$tag" --repo "$GITHUB_REPOSITORY" --clobber \
    "$out/game.apk" "$out/game-windows.zip" "$out/game-linux.zip" \
    "$out/game-android.pck" "$out/game-desktop.pck"
again gh release upload "$tag" --repo "$GITHUB_REPOSITORY" --clobber "$out/version.json"
again gh release edit "$tag" --repo "$GITHUB_REPOSITORY" --title "Wersja testowa $version (kompilacja $build)" --notes "$notes"
echo "Published build $build: https://github.com/$GITHUB_REPOSITORY/releases/tag/$tag"
