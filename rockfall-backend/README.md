
# Rockfall Backend (Full-Logic)

FastAPI backend wrapping a raster-based rockfall model (from exercise-rockfallmodel).

## Endpoints

- `GET /health` — health check
- `POST /simulate` — form-data upload:
  - `dem_ascii`: ASCII GRID DEM file
  - `start_ascii`: ASCII GRID of start points (1 = start)
  - `slopeangleparameter` (float, default 0.455)
  - `use_steepest` (bool, default true)
  - `hotspot_kernel` (int, default 2)
  - `hotspot_threshold` (0..1, default 0.5)

Returns JSON with file paths to generated heatmap/hotspots PNG and output ASCII grid.

- `POST /alerts/email` (requires SMTP env vars)
- `POST /alerts/sms` (requires Twilio env vars)

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./run.sh
```

Visit: http://localhost:8000/docs

## Env Vars

- `OUTPUT_DIR` — where to save outputs (default `/tmp/rockfall`)
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `FROM_EMAIL`
- `TWILIO_SID`, `TWILIO_AUTH`, `TWILIO_FROM`

## Notes

- The simulation uses the original *full logic* loop: downhill stepping based on local flow direction with a slope stop condition.
- Upload standard ASCII GRID rasters for both DEM and startpoints.
