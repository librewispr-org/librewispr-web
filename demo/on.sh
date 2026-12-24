#!/usr/bin/env bash
# APP=folder of the application  MODELS=folder with its models  on.sh SCRIPT ARGS...   the private sound system, the viewer's display (88) and the presenter's (89)
T=$APP/tests/tools W=$(cd "$(dirname "$0")" && pwd)
export XCURSOR_SIZE=48 DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent VIEW=:88 SHOW=:89 LOOK=${LOOK:-light}
[ $LOOK = dark ] && theme=Adwaita:dark || theme=Adwaita
exec "$T/quiet.sh" env SOTTO_TEST_DISPLAY=89 SOTTO_TEST_SCREEN=1920x1080 "$T/nested.sh" env GSETTINGS_BACKEND=keyfile XDG_CONFIG_HOME=$W/wm GDK_SCALE=2 GTK_THEME=$theme SOTTO_TEST_DISPLAY=88 SOTTO_TEST_SCREEN=${VIEW_SIZE:-2200x1500} "$T/nested.sh" \
  env -u GSETTINGS_BACKEND -u XDG_CONFIG_HOME -u GDK_SCALE -u GTK_THEME DISPLAY=:88 uv run --no-project --with playwright --with python-xlib --with pillow --with numpy python "$@"
