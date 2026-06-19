#!/bin/bash
export DISPLAY=:1
export PULSE_SERVER=none
export PULSE_RUNTIME_PATH=
exec /usr/bin/anydesk "$@"
