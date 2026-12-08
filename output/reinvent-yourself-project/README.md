Rebuild: run prep.py on the source (writes fr/ and bg/ frames), put the fonts (local.css + woff2) and the map JSONs
(countries-50m.json, us-states.json, topojson-client.min.js) next to index.html, serve the folder on :8765,
render segments with `node render.js seg <startFrame> <endFrame> out.mp4` (1260 frames), mix with mix.py, then mux.
