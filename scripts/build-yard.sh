#!/bin/sh
# Rebuild the 3D yard. Needs Node. Run from the repository root.
npm install --no-save three@0.188.0 esbuild
npx esbuild src/yard.js --bundle --minify --format=esm --outfile=assets/yard.js
