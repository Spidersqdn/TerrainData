# TerrainData
AirNavFlow country Terrarium PNG terrain (z0–10) for MM, LA, KH, VN, MY, SG. Planning only; not certified for navigation.

- Pages: https://spidersqdn.github.io/TerrainData/
- Release: `terraindata-z10`; no PMTiles committed to Git.
- Settings → Pages → Source: GitHub Actions (one-time setup).
- Actions → Build and deploy → Run workflow → ALL or an individual country. DEPLOY republishes the Release without rebuilding. Single-country updates preserve the other countries.
- The workflow generates all six GeoJSON regions from Natural Earth 1:10m admin-0 countries (v5.1.2), buffered 40 km in local metric projections. Download the regions from the run artifact for inspection. Border tiles and buffer areas deliberately overlap; no political or certified aviation boundary interpretation.
- Candidate site must be strictly below 900 MB (decimal). After deployment the workflow checks each file with Range 0–126, status 206, content range/size and PMTiles v3 signature.
- Data: [Mapzen / AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/). Terrain/obstacle clearance must use official aeronautical data.
- Boundaries: [Natural Earth public domain](https://www.naturalearthdata.com/about/terms-of-use/). Coverage is approximate and not a guarantee of offshore or FIR coverage.

### Malaysia + Singapore (combined)
- Select `MY-SG` to rebuild `MY-SG-terrain.pmtiles` from the union of both buffered regions at unchanged maximum zoom. `ALL` rebuilds the five available packs.
- Separate MY and SG PMTiles are retired only after the shared file is present and the deployed site passes Range and size validation. Source regions remain reproducible; older app clients must update to use MS.
- Workflow changes on main automatically redeploy the existing Release. To rebuild after a geometry change, use manual dispatch.
