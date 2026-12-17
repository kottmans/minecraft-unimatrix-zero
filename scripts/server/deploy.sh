#!/bin/bash
# Update the Unimatrix Zero server to the release in this folder. Run on Picard:
#
#   bash deploy.sh
#
# `staging.py stage --previous` puts this script into a release package. It checks
# the package and the server, saves the world and settings, installs the release
# and starts the server. If anything goes wrong, it puts the previous release back.
#
# It deletes nothing: whatever it replaces goes to kept-DATE beside this script.
# See docs/OPERATIONS.md, section 9.5.
#
# There is no `set -e` on purpose. Bash ignores it inside `a && b`, `if` and
# functions called from them, so every step here checks its own result.
set -uo pipefail
export LC_ALL=C

F=$(cd "$(dirname "$0")" && pwd) || exit 1
DATA=${DATA:-/mnt/applications/appdata/minecraft}
MC=${MC:-itzg-minecraft-server}
WAIT=${WAIT:-3}        # seconds between two looks at the starting server
TRIES=${TRIES:-200}    # looks before giving up
KEEP="$F/kept-$(date +%Y%m%d-%H%M%S)"
NEW="$F/SHA512SUMS"
OLD="$F/PREVIOUS_SHA512SUMS"
DONE='\]: Done \([0-9]+(\.[0-9]+)?s\)! For help'
SAVED='All dimensions are saved'

stopped=no   # the server may be down because of us
changed=no   # files of the server may have changed

say() {
  echo "$*"
  if [ -d "$KEEP" ]; then echo "$(date +%T) $*" >> "$KEEP/log.txt"; fi
}

refuse() { say "STOPPED: $*"; say "Nothing was changed."; exit 1; }

# --- Lists of files -----------------------------------------------------------

# The lines of list $1 for files below $2/.
part() { grep -E "^[0-9a-f]{128}  $2/" "$1" | sort; }

# Hash the files below folder $1, named as in a list. Extra arguments go to find.
hashes() {
  local top=$1; shift
  (cd "$top" && find "$@" -type f -exec sha512sum {} +) | sort
}

# The JARs the server has now.
live_mods() { hashes "$DATA" mods -maxdepth 1 -name '*.jar'; }

# Names of the data packs in list $1.
packs() { part "$1" datapacks | sed -E 's|^[0-9a-f]+  datapacks/([^/]+)/.*|\1|' | sort -u; }

# Does the server hold exactly the mods, trees and data packs of list $1?
matches() {
  local found name
  found=$(live_mods) || return 1
  [ "$found" = "$(part "$1" mods)" ] || { say "  its mods are different"; return 1; }
  if [ -n "$(part "$1" trees)" ]; then
    found=$(hashes "$DATA" trees) || return 1
    [ "$found" = "$(part "$1" trees)" ] || { say "  its trees folder is different"; return 1; }
  elif [ -e "$DATA/trees" ]; then
    say "  it has a trees folder that this release does not know"; return 1
  fi
  for name in $(packs "$1"); do
    found=$(cd "$DATA/world" && find "datapacks/$name" -type f -exec sha512sum {} + | sort) || return 1
    [ "$found" = "$(part "$1" "datapacks/$name")" ] || { say "  its data pack $name is different"; return 1; }
  done
}

# --- Server -------------------------------------------------------------------

# Without the lock (9), which a server started from here could otherwise keep.
docker() { command docker "$@" 9>&-; }

state() { docker inspect -f "{{.State.$1}}" "$MC" 2>/dev/null; }

# Does the server's log since $1 have a line like $2? The log goes into a variable
# first: `docker logs | grep -q` can fail when grep stops reading early.
logged() {
  local log
  log=$(docker logs --since "$1" "$MC" 2>&1) || return 1
  grep -Eq "$2" <<< "$log"
}

# True only when the server is really down, whatever `docker stop` says.
stop_server() {
  docker stop -t 120 "$MC" > /dev/null
  [ "$(state Running)" = false ]
}

# Start the server and wait until it works with the files of list $1.
start_server() {
  local started try good=0 enabled name
  docker start "$MC" > /dev/null || { say "  it could not be started"; return 1; }
  started=$(state StartedAt)
  [ -n "$started" ] || return 1
  for ((try = 1; ; try++)); do
    [ "$(state Running)" = true ] && [ "$(state StartedAt)" = "$started" ] || { say "  it stopped again while starting"; return 1; }
    logged "$started" "$DONE" && break
    [ "$try" -lt "$TRIES" ] || { say "  it did not finish starting"; return 1; }
    sleep "$WAIT"
  done
  # It must answer three times in a row: a server can crash right after "Done".
  for ((try = 1; good < 3; try++)); do
    if docker exec "$MC" mc-health > /dev/null 2>&1; then good=$((good + 1)); else good=0; fi
    [ "$try" -lt 20 ] || { say "  it does not answer"; return 1; }
    sleep "$WAIT"
  done
  docker exec "$MC" rcon-cli list > /dev/null 2>&1 || { say "  its console does not answer"; return 1; }
  enabled=$(docker exec "$MC" rcon-cli datapack list enabled 2>&1) || return 1
  for name in $(packs "$1"); do
    grep -Fq "[file/$name " <<< "$enabled" || { say "  its data pack $name is not switched on"; return 1; }
  done
  matches "$1" || return 1
  [ "$(state Running)" = true ] && [ "$(state StartedAt)" = "$started" ] || { say "  it stopped again"; return 1; }
}

# --- When something goes wrong ------------------------------------------------

# Put the previous release, its world and its settings back.
put_back() {
  local item name line now
  stop_server || { say "The server does not stop, so its files were left alone."; return 1; }
  # First unpack the saved copy and compare it, then move anything.
  mkdir "$KEEP/restored" "$KEEP/failed" "$KEEP/failed/mods" || return 1
  tar -xpf "$KEEP/before.tar" -C "$KEEP/restored" || { say "The saved copy could not be unpacked."; return 1; }
  tar -df "$KEEP/before.tar" -C "$KEEP/restored" > /dev/null || { say "The unpacked copy is not complete."; return 1; }
  for item in world config trees; do
    if [ -e "$DATA/$item" ]; then mv -T "$DATA/$item" "$KEEP/failed/$item" || return 1; fi
    if [ -e "$KEEP/restored/$item" ]; then mv -T "$KEEP/restored/$item" "$DATA/$item" || return 1; fi
  done
  now=$(live_mods) || return 1
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    name=${line#*  }
    mv -T "$DATA/$name" "$KEEP/failed/$name" || return 1
  done < <(comm -13 <(part "$OLD" mods) <(echo "$now"))
  if [ -d "$KEEP/old/mods" ]; then
    for name in "$KEEP"/old/mods/*.jar; do
      [ -e "$name" ] || continue
      mv -T "$name" "$DATA/mods/$(basename "$name")" || return 1
    done
  fi
  matches "$OLD" || return 1
}

fail() {
  say "PROBLEM: $*"
  if [ "$stopped" = no ]; then
    say "The server was not touched and is still running version $from."
  elif [ "$changed" = no ]; then
    say "No file of the server was changed. Starting version $from again..."
    if start_server "$OLD"; then say "Version $from is running again. Nothing is lost."
    else say "The server is NOT running properly. Its files are unchanged."; fi
  else
    say "Putting version $from back..."
    if put_back && start_server "$OLD"; then say "Version $from is running again, with the world as it was before the update."
    else say "The server is NOT running properly. Do not delete anything: the world from before is in $KEEP/before.tar"; fi
  fi
  if [ -f "$KEEP/log.txt" ]; then say "These messages are also in $KEEP/log.txt"; fi
  exit 1
}

# --- Checks: nothing is changed yet -------------------------------------------

for tool in docker sha512sum tar flock find comm; do
  type -P "$tool" > /dev/null || refuse "this computer has no $tool. Run this in Picard's terminal."
done
[ -f "$NEW" ] && [ -f "$OLD" ] && [ -f "$F/VERSIONS" ] && [ -d "$F/mods" ] || refuse "this is not a complete release package."
read -r from to < "$F/VERSIONS" || refuse "this package does not say which version it is."
[ -f "$DATA/world/level.dat" ] && [ -d "$DATA/mods" ] && [ -d "$DATA/config" ] && [ -f "$DATA/whitelist.json" ] \
  || refuse "there is no server in $DATA."

exec 9> "$(dirname "$F")/.deploy.lock" || refuse "the lock file could not be made."
flock -n 9 || refuse "another update is running."

(cd "$F" && sha512sum --strict --quiet -c SHA512SUMS) || refuse "this package is damaged."
folders=()
for item in mods trees datapacks config; do if [ -e "$F/$item" ]; then folders+=("$item"); fi; done
[ "$(cd "$F" && find "${folders[@]}" ! -type d | sort)" = "$(part "$NEW" '(mods|trees|datapacks|config)' | sed -E 's/^[0-9a-f]+  //' | sort)" ] \
  || refuse "this package has files that are not in its list."
[ "$(state Running)" = true ] || refuse "the server is not running. Start it first, so that we know it worked before the update."
[ "$(live_mods)" != "$(part "$NEW" mods)" ] || [ "$(part "$NEW" mods)" = "$(part "$OLD" mods)" ] \
  || refuse "version $to is already installed."
matches "$OLD" || refuse "this server does not run version $from as it was released."

items=(world config)
if [ -e "$DATA/trees" ]; then items+=(trees); fi
saved=$(cd "$DATA" && du -sk "${items[@]}" | awk '{ sum += $1 } END { print sum }') || refuse "the world could not be measured."
package=$(du -sk "$F" | awk '{ print $1 }')
# Room for the saved copy, for unpacking it again, for the new files, and 1 GB more.
needed=$((2 * saved + package + 1048576))
free=$(df -Pk "$F" | awk 'NR == 2 { print $4 }')
[ "$free" -ge "$needed" ] || refuse "there is too little room: $((free / 1048576)) GB free, $((needed / 1048576 + 1)) GB needed."
say "1/5 Package and server checked: version $from to $to"

# --- Copy the new files next to the server, which is still running ------------

mkdir "$KEEP" "$KEEP/new" "$KEEP/new/mods" "$KEEP/old" || fail "the folder for saved files could not be made."
added=$(comm -13 <(part "$OLD" mods) <(part "$NEW" mods) | sed -E 's/^[0-9a-f]+  //')
removed=$(comm -23 <(part "$OLD" mods) <(part "$NEW" mods) | sed -E 's/^[0-9a-f]+  //')
while IFS= read -r name; do
  if [ -n "$name" ]; then cp "$F/$name" "$KEEP/new/$name" || fail "the new files could not be copied."; fi
done <<< "$added"
for item in trees datapacks config; do
  if [ -d "$F/$item" ]; then cp -r "$F/$item" "$KEEP/new/" || fail "the new files could not be copied."; fi
done
extra=$(comm -23 <(hashes "$KEEP/new" . | sed 's|  \./|  |' | sort) <(sort "$NEW")) || fail "the copied files could not be checked."
[ -z "$extra" ] || fail "the copied files are damaged."
# Files made by root are unreadable to the server, so give them its user.
chown -R --reference="$DATA/whitelist.json" "$KEEP/new" && chmod -R u+rwX,go+rX "$KEEP/new" \
  || fail "the new files could not be given to the server's user."

# --- Stop the server and save the world ---------------------------------------

# From here on, Ctrl+C and closing the terminal do nothing: the update finishes or is put back.
trap '' INT TERM HUP
say "Stopping the server. This takes a few minutes and cannot be interrupted."
asked=$(date -u +%Y-%m-%dT%H:%M:%SZ)
stopped=yes
stop_server || fail "the server did not stop."
logged "$asked" "$SAVED" || fail "the server did not say that it saved the world."
say "2/5 Server stopped, world saved by the game"

tar -cf "$KEEP/before.tar" -C "$DATA" "${items[@]}" || fail "the world could not be copied."
tar -df "$KEEP/before.tar" -C "$DATA" > /dev/null || fail "the copy of the world is not the same as the world."
[ "$(state Running)" = false ] || fail "something started the server during the update."
say "3/5 World and settings saved ($(du -h "$KEEP/before.tar" | cut -f1)) and compared"

# --- Install: only moves from here --------------------------------------------

# Move what is at $1 in the server's folder aside, and the new $2 (if any) to its place.
swap() {
  local folder
  if [ -e "$DATA/$1" ]; then
    mkdir -p "$KEEP/old/$(dirname "$1")" && mv -T "$DATA/$1" "$KEEP/old/$1" || return 1
  fi
  [ -n "$2" ] || return 0
  folder=$(dirname "$DATA/$1")
  if [ ! -d "$folder" ]; then
    mkdir -p "$folder" && chown --reference="$DATA/whitelist.json" "$folder" || return 1
  fi
  mv -T "$KEEP/new/$2" "$DATA/$1"
}

changed=yes
while IFS= read -r name; do
  if [ -n "$name" ]; then swap "$name" "" || fail "an old mod could not be moved: $name"; fi
done <<< "$removed"
while IFS= read -r name; do
  if [ -n "$name" ]; then swap "$name" "$name" || fail "a new mod could not be installed: $name"; fi
done <<< "$added"
if [ -d "$KEEP/new/trees" ]; then swap trees trees || fail "the trees folder could not be installed."
else swap trees "" || fail "the old trees folder could not be moved."; fi
for name in $(sort -u <(packs "$OLD") <(packs "$NEW")); do
  if [ -d "$KEEP/new/datapacks/$name" ]; then swap "world/datapacks/$name" "datapacks/$name" || fail "a data pack could not be installed: $name"
  else swap "world/datapacks/$name" "" || fail "an old data pack could not be moved: $name"; fi
done
while IFS= read -r name; do
  if [ -n "$name" ]; then swap "$name" "$name" || fail "a setting could not be installed: $name"; fi
done < <(part "$NEW" config | sed -E 's/^[0-9a-f]+  //')
matches "$NEW" || fail "the installed files are not those of version $to."
say "4/5 Version $to installed: $(live_mods | wc -l) mods, same world. Starting it..."

start_server "$NEW" || fail "version $to does not work."
say "5/5 SERVER IS UP with version $to"
say "The world from before the update is in $KEEP/before.tar"
