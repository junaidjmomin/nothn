
import os
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import numpy as np
import tempfile
from .simulation import simulate_rockfall_ascii, hotspots_from_outarr
from .utils import save_heatmap_png
from .alerts import send_email_alert, send_sms_alert

app = FastAPI(title="Rockfall Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUT_DIR = os.getenv("OUTPUT_DIR", "/tmp/rockfall")
os.makedirs(OUTPUT_DIR, exist_ok=True)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/simulate")
async def simulate(
    dem_ascii: UploadFile = File(..., description="ASCII GRID DEM"),
    start_ascii: UploadFile = File(..., description="ASCII GRID start points (1=start)"),
    slopeangleparameter: float = Form(0.455),
    use_steepest: bool = Form(True),
    hotspot_kernel: int = Form(2),
    hotspot_threshold: float = Form(0.5)
):
    # Save uploads to temp files
    with tempfile.NamedTemporaryFile(delete=False, suffix=".asc") as dtmp:
        dpath = dtmp.name
        dtmp.write(await dem_ascii.read())
    with tempfile.NamedTemporaryFile(delete=False, suffix=".asc") as stmp:
        spath = stmp.name
        stmp.write(await start_ascii.read())

    try:
        outarr, header = simulate_rockfall_ascii(dpath, spath, slopeangleparameter, use_steepest)
        # Derive hotspots
        coords, density, mask = hotspots_from_outarr(outarr, hotspot_kernel, hotspot_threshold)

        # Save outputs
        heatmap_png = os.path.join(OUTPUT_DIR, "heatmap.png")
        mask_png = os.path.join(OUTPUT_DIR, "hotspots.png")
        ascii_out = os.path.join(OUTPUT_DIR, "rockfall_out.asc")

        # Save heatmap and mask images
        save_heatmap_png(density, heatmap_png)
        save_heatmap_png(mask, mask_png)

        # Save ASCII grid with header
        # Build header + grid text
        header_full = header + "\n"
        grid_txt = "\n".join(" ".join(str(int(v)) for v in row) for row in outarr)
        with open(ascii_out, "w") as f:
            f.write(header_full)
            f.write(grid_txt)

        return JSONResponse({
            "message": "simulation complete",
            "outputs": {
                "heatmap_png": heatmap_png,
                "hotspots_png": mask_png,
                "out_ascii": ascii_out,
            },
            "hotspots_count": len(coords),
            "hotspots_sample": coords[:100]
        })
    finally:
        try: os.remove(dpath)
        except: pass
        try: os.remove(spath)
        except: pass

@app.post("/alerts/email")
async def alerts_email(to: str = Form(...), subject: str = Form("Rockfall Alert"), body: str = Form("Hazard threshold exceeded.")):
    recipients = [x.strip() for x in to.split(",") if x.strip()]
    send_email_alert(recipients, subject, body)
    return {"status": "sent", "recipients": recipients}

@app.post("/alerts/sms")
async def alerts_sms(to: str = Form(...), body: str = Form("Hazard threshold exceeded.")):
    send_sms_alert(to, body)
    return {"status": "sent", "recipient": to}

