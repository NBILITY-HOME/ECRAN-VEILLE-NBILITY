#!/bin/bash
export LIBGL_ALWAYS_SOFTWARE=1 __GLX_VENDOR_LIBRARY_NAME=mesa __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json ANGLE="--use-angle=gl-egl --enable-gpu"
exec nice -n 15 node rendu.mjs "$@"
