#!/bin/bash
# usage: dl.sh N URL ...
cd /home/user/wanlly/pirate/clips
while [ $# -gt 1 ]; do f=$(printf clip%02d.mp4 $1); [ -s $f ] || curl -s -o $f "$2"; shift 2; done; ls
