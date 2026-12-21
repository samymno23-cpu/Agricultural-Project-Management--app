set -e
export PORT=3212
tmpdir=$(mktemp -d)
export TEAM_FILE=$tmpdir/team.json EDITOR_KEY=$(openssl rand -hex 24) VIEW_KEY=$(openssl rand -hex 24)
export TEAM_USERS="[{\"name\":\"manager\",\"role\":\"engineer\",\"token\":\"$EDITOR_KEY\"},{\"name\":\"reader\",\"role\":\"supervisor\",\"token\":\"$VIEW_KEY\"}]"
node index.js &
pid=$!
trap 'kill $pid; rm -f "$TEAM_FILE" "$TEAM_FILE.previous"; rmdir "$tmpdir"' EXIT
sleep .4
python tests/field.py
