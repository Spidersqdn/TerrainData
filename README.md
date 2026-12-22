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

### Malaysia + Singapore migration
- Select `MY-SG` in the workflow to build `MY-SG-terrain.pmtiles` from the union of both existing buffered coverage geometries at the same maximum zoom. The workflow reports the candidate savings relative to the old two files.
- During migration, `MY` and `SG` remain published for existing clients. Do not retire the old assets until the combined app and offline downloads are verified. `ALL` still rebuilds the legacy country files during this stage.
- The site size guard applies to the temporary combined and legacy files as well; if over capacity, the workflow fails before uploading the new file.
