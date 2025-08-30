
import numpy as np
import math
from typing import Tuple, List, Optional

# ---- Grid ASCII readers (float/int) ----
def gridasciitonumpyarrayfloat(ingridfilefullpath: str):
    i=0
    row=0
    headerstr=''
    infile=open(ingridfilefullpath, "r")
    for line in infile:
        if i==0:
            ncols=int(line.strip().split()[-1])
            headerstr+=line
        elif i==1:
            nrows=int(line.strip().split()[-1])
            headerstr += line
        elif i==2:
            xllcorner=float(line.strip().split()[-1])
            headerstr += line
        elif i==3:
            yllcorner=float(line.strip().split()[-1])
            headerstr += line
        elif i==4:
            cellsize=float(line.strip().split()[-1])
            headerstr += line
        elif i==5:
            NODATA_value=float(line.strip().split()[-1])
            arr=np.zeros((nrows, ncols), dtype=float)
            arr[:,:]=NODATA_value
            headerstr += line.replace("\n","")
        elif i > 5:
            col = 0
            while col < ncols:
                for item in line.strip().split():
                    arr[row, col] = float(item)
                    col += 1
            row += 1
        i += 1
    infile.close()
    return arr, ncols, nrows, xllcorner, yllcorner, cellsize, NODATA_value, headerstr

def gridasciitonumpyarrayint(ingridfilefullpath: str):
    i=0
    row = 0
    headerstr=''
    infile=open(ingridfilefullpath, "r")
    for line in infile:
        if i==0:
            ncols=int(line.strip().split()[-1])
            headerstr+=line
        elif i==1:
            nrows=int(line.strip().split()[-1])
            headerstr += line
        elif i==2:
            xllcorner=float(line.strip().split()[-1])
            headerstr += line
        elif i==3:
            yllcorner=float(line.strip().split()[-1])
            headerstr += line
        elif i==4:
            cellsize=float(line.strip().split()[-1])
            headerstr += line
        elif i==5:
            NODATA_value=float(line.strip().split()[-1])
            arr=np.zeros((nrows, ncols), dtype=int)
            arr[:,:]=NODATA_value
            headerstr += line.replace("\n","")
        elif i>5:
            col=0
            while col<ncols:
                for item in line.strip().split():
                    arr[row,col]=float(item)
                    col+=1
            row+=1
        i+=1
    infile.close()
    return arr, ncols, nrows, xllcorner, yllcorner, cellsize, NODATA_value, headerstr

# ---- Flow direction helpers ----
def flowdirection_to_lowestcell(demarr: np.ndarray, inrow: int, incolumn: int) -> int:
    z_center=demarr[inrow, incolumn]
    if inrow > 0 and inrow < demarr.shape[0]-1 and incolumn >0 and incolumn<demarr.shape[1]-1:
        zmin = z_center
        flowdir = 0
        if demarr[inrow + 0, incolumn + 1] <= zmin:
            zmin = demarr[inrow + 0, incolumn + 1]; flowdir = 1
        if demarr[inrow + 1, incolumn + 1] <= zmin:
            zmin = demarr[inrow + 1, incolumn + 1]; flowdir = 2
        if demarr[inrow + 1, incolumn + 0] <= zmin:
            zmin = demarr[inrow + 1, incolumn + 0]; flowdir = 4
        if demarr[inrow + 1, incolumn - 1] <= zmin:
            zmin = demarr[inrow + 1, incolumn - 1]; flowdir = 8
        if demarr[inrow + 0, incolumn - 1] <= zmin:
            zmin = demarr[inrow + 0, incolumn - 1]; flowdir = 16
        if demarr[inrow - 1, incolumn - 1] <= zmin:
            zmin = demarr[inrow - 1, incolumn - 1]; flowdir = 32
        if demarr[inrow - 1, incolumn - 0] <= zmin:
            zmin = demarr[inrow - 1, incolumn - 0]; flowdir = 64
        if demarr[inrow - 1, incolumn + 1] <= zmin:
            zmin = demarr[inrow - 1, incolumn + 1]; flowdir = 128
    else:
        flowdir=0
    return flowdir

def flowdirection_to_steepestpath(demarr: np.ndarray, inrow: int, incolumn: int, cellsize: float) -> int:
    z_center=demarr[inrow, incolumn]
    if inrow > 0 and inrow < demarr.shape[0]-1 and incolumn >0 and incolumn<demarr.shape[1]-1:
        slopetan = 0.0
        flowdir = 0
        if (z_center-demarr[inrow + 0, incolumn + 1])/cellsize >= slopetan:
            slopetan = (z_center - demarr[inrow + 0, incolumn + 1])/cellsize; flowdir = 1
        if (z_center-demarr[inrow + 1, incolumn + 1])/(cellsize * math.sqrt(2)) >= slopetan:
            slopetan = (z_center - demarr[inrow + 1, incolumn + 1])/(cellsize * math.sqrt(2)); flowdir = 2
        if (z_center - demarr[inrow + 1, incolumn + 0])/cellsize >= slopetan:
            slopetan = (z_center - demarr[inrow + 1, incolumn + 0])/cellsize; flowdir = 4
        if (z_center - demarr[inrow + 1, incolumn - 1])/(cellsize * math.sqrt(2)) >= slopetan:
            slopetan = (z_center - demarr[inrow + 1, incolumn - 1])/(cellsize * math.sqrt(2)); flowdir = 8
        if (z_center - demarr[inrow + 0, incolumn - 1])/cellsize >= slopetan:
            slopetan = (z_center - demarr[inrow + 0, incolumn - 1])/cellsize; flowdir = 16
        if (z_center - demarr[inrow - 1, incolumn - 1])/(cellsize * math.sqrt(2)) >= slopetan:
            slopetan = (z_center - demarr[inrow - 1, incolumn - 1])/(cellsize * math.sqrt(2)); flowdir = 32
        if (z_center - demarr[inrow - 1, incolumn - 0])/cellsize >= slopetan:
            slopetan = (z_center - demarr[inrow - 1, incolumn - 0])/cellsize; flowdir = 64
        if (z_center - demarr[inrow - 1, incolumn + 1])/(cellsize * math.sqrt(2)) >= slopetan:
            slopetan = (z_center - demarr[inrow - 1, incolumn + 1])/(cellsize * math.sqrt(2)); flowdir = 128
    else:
        flowdir=0
    return flowdir

# ---- Core simulation (full logic) ----
def simulate_rockfall_ascii(
    dem_path: str,
    start_path: str,
    slopeangleparameter: float = 0.455,
    use_steepest: bool = True
):
    # Read inputs
    dem = gridasciitonumpyarrayfloat(dem_path)
    demarr = dem[0]
    demcols = dem[1]; demrows = dem[2]
    cellsize = dem[5]; headerstr = dem[7]

    startarr = gridasciitonumpyarrayint(start_path)[0]

    rows, cols = demarr.shape
    outarr = np.zeros((rows, cols), dtype=int)

    i = 0; count = 0
    while i < rows:
        j = 0
        while j < cols:
            if startarr[i, j] == 1:
                z0 = demarr[i, j]
                flowlength = 0.0
                stopcondition = 0
                slope = 0.0
                x = i; y = j
                outarr[i, j] += 1

                # initial direction
                flowdir = flowdirection_to_steepestpath(demarr, x, y, cellsize) if use_steepest else flowdirection_to_lowestcell(demarr, x, y)

                while x>=0 and x<rows and y>=0 and y<cols and stopcondition == 0:
                    flowdir = flowdirection_to_lowestcell(demarr, x, y)

                    if flowdir==1:
                        y+=1; flowlength+=cellsize
                    elif flowdir==2:
                        x+=1; y+=1; flowlength += cellsize * math.sqrt(2)
                    elif flowdir==4:
                        x+=1; flowlength += cellsize
                    elif flowdir==8:
                        x+=1; y-=1; flowlength += cellsize * math.sqrt(2)
                    elif flowdir==16:
                        y-=1; flowlength += cellsize
                    elif flowdir==32:
                        x-=1; y-=1; flowlength += cellsize * math.sqrt(2)
                    elif flowdir==64:
                        x-=1; flowlength += cellsize
                    elif flowdir==128:
                        x-=1; y+=1; flowlength += cellsize * math.sqrt(2)
                    else:
                        stopcondition = 1
                        break

                    z1 = demarr[x, y]
                    if flowlength>0:
                        slope=(z0 - z1)/flowlength
                    else:
                        stopcondition=1

                    if slope < slopeangleparameter:
                        stopcondition = 1

                    outarr[x, y] = 1
                    count += 1
            j += 1
        i += 1

    return outarr, headerstr

def hotspots_from_outarr(outarr: np.ndarray, kernel: int = 1, threshold: float = 0.5):
    # Simple dilation + density to score hotspots (hackathon-friendly)
    from scipy.ndimage import uniform_filter
    # Convert to float and compute local density
    local = uniform_filter(outarr.astype(float), size=kernel*2+1, mode="nearest")
    # Normalize to [0,1]
    if local.max() > 0:
        local = local / local.max()
    hotspots_mask = (local >= threshold).astype(int)
    coords = np.argwhere(hotspots_mask == 1)
    return coords.tolist(), local, hotspots_mask
