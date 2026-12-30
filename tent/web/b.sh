python3 pk/patch.py && npx esbuild game.js --bundle --minify --format=esm --target=safari15 --outfile=game.min.js 2>&1 | grep -i "error\|warn"; true
