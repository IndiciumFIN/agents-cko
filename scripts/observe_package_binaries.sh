#!/bin/sh
# Runs only in a disposable exact candidate image; packages are never installed.
set -eu
export LC_ALL=C
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$work"
kind="$1"
case "$kind" in
  deb)
    chmod 0755 "$work"
    if ! apt-get -o APT::Update::Error-Mode=any -o Acquire::AllowInsecureRepositories=false -o Acquire::AllowDowngradeToInsecureRepositories=false update >&2; then exit 3; fi ;;
  apk)
    if ! apk update >&2; then exit 3; fi ;;
  *) exit 2 ;;
esac
while IFS="$(printf '\t')" read -r name version arch; do
  [ -n "$name" ] || continue
  mkdir -p "$work/pkg"
  cd "$work/pkg"
  state=HOLD_UNAVAILABLE
  digest=-
  if [ "$kind" = deb ]; then
    # Set mode while root still owns the directory: FOWNER is deliberately absent.
    chmod 0755 "$work/pkg"
    chown _apt "$work/pkg"
    spec="$name:$arch=$version"
    [ "$arch" != all ] || spec="$name=$version"
    if apt-get -o APT::Get::AllowUnauthenticated=false -o Acquire::AllowInsecureRepositories=false download "$spec" >&2; then
      set -- ./*.deb
      if [ "$#" -eq 1 ] && [ -f "$1" ] &&
         [ "$(dpkg-deb -f "$1" Package)" = "$name" ] &&
         [ "$(dpkg-deb -f "$1" Version)" = "$version" ] &&
         [ "$(dpkg-deb -f "$1" Architecture)" = "$arch" ]; then
        hash="$(sha256sum "$1" | cut -d' ' -f1)"
        if apt-cache show "$spec" | grep -Fx "SHA256: $hash" >/dev/null; then
          state=PASS_APT_AUTHENTICATED_REPOSITORY_OBSERVATION
          digest="$hash"
        else state=HOLD_INDEX_HASH_MISMATCH; fi
      else state=HOLD_BINARY_IDENTITY; fi
    fi
  else
    if apk fetch --output "$work/pkg" "$name=$version" >&2; then
      set -- ./*.apk
      if [ "$#" -eq 1 ] && [ -f "$1" ] && [ "${1#./}" = "$name-$version.apk" ] && apk verify "$1" >&2; then
        state=PASS_APK_SIGNATURE_NAME_VERSION_ONLY
        digest="$(sha256sum "$1" | cut -d' ' -f1)"
      else state=HOLD_BINARY_IDENTITY_OR_SIGNATURE; fi
    fi
  fi
  printf '%s\t%s\t%s\t%s\t%s\n' "$name" "$version" "$arch" "$state" "$digest"
  cd "$work"
  rm -rf "$work/pkg"
done
