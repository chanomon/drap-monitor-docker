#!/usr/bin/env python3
#
# NOAAa DRAP model implementation
# 
# Copyright (C) 2021 Author:Elizandro Huipe Domratcheva (hdomeli@gmail.com)
#                      
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import math
import numpy as np
#import matplotlib as mpl
import matplotlib.pyplot as plt
#mpl.use('TkAgg')  # Usa el backend TkAgg (interactivo)
#import matplotlib.patches as mpatches
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import ephem
from datetime import datetime
#import turtle
import geopy.distance
#import matplotlib.cm as cm
#import pandas as pd
#from tqdm import tqdm
#import glob
#import time as TIME
import os
#mpl.rcParams["savefig.directory"] = './'
nearside = ccrs.NearsidePerspective(central_latitude=0)#sun_lat)
carree = ccrs.PlateCarree(central_longitude=180.0)
#global parameters
RT = geopy.distance.EARTH_RADIUS #[km]  earth radius
proj = ccrs.NearsidePerspective()

DATA_DIR = "/data"
FLUX_FILE = os.path.join(DATA_DIR, "ultimo_flujo.txt")
PLOT_FILE = os.path.join(DATA_DIR, "last_plot.png")

DEFAULT_TIME = "1970-01-01T00:00:00Z"
DEFAULT_FLUX = 30e-4

def parse_flux_file():
    """Lee el archivo y devuelve (timestamp_str, flux) o (None, None) si falla"""
    if not os.path.exists(FLUX_FILE):
        return None, None
    try:
        with open(FLUX_FILE, 'r') as f:
            line = f.readline().strip()
        if '|' not in line:
            return None, None
        ts, flux_str = line.split('|', 1)
        flux = float(flux_str)
        return ts, flux
    except Exception:
        return None, None
def subsolarpoint(dt_object):#subsolar point from datetime  object
    dt_str = dt_object.strftime("%Y/%m/%d %H:%M:%S")
    greenwich = ephem.Observer()
    greenwich.lat = "0"
    greenwich.lon = "0"
    greenwich.date = dt_str#datetime
    sun = ephem.Sun(greenwich)
    sun.compute(greenwich.date)
    sun_lon = math.degrees(sun.ra - greenwich.sidereal_time() )
    if sun_lon < -180.0 :
      sun_lon = 360.0 + sun_lon 
    elif sun_lon > 180.0 :
      sun_lon = sun_lon - 360.0
    sun_lat = math.degrees(sun.dec)
    return(sun_lon,sun_lat)

def calc_param(flux,dt_object):        #calculate parameters of solar afectation 
    if flux <= 0:
        flux = 1e-12 # to avoid no positives log values
    freqs = np.arange(5,40)#[5,10,15,25,30,35]    #(AFradius for frequencies and subsolarpoints) 
    lon_sun,lat_sun = subsolarpoint(dt_object)
    fdic = {}
    HAF = (10 * math.log10(flux) + 65)
    for f in freqs:
        ratio = (f / HAF) ** (4 / 3)
        ratio = np.clip(ratio, -1.0, 1.0) # to avoid nan in arcos
        try:
            chirad = np.arccos(ratio)  # Intenta calcular el arco coseno
            r_sun = chirad * RT  # Calcula el radio de afectación
        except ValueError:  # Captura el error si ratio está fuera del rango [-1, 1]
            r_sun = 0.0  # Asigna 0.0 si no se puede calcular chirad
        fdic[str(f)]=[r_sun]
    for f in range(len(freqs)):
        if f == len(freqs)-1:
            fdic[str(freqs[f])].append(0.0)
        else:
            fdic[str(freqs[f])].append(fdic[str(freqs[f+1])][0])
            
    return lon_sun,lat_sun,fdic

def returnpointsAF3(lonlist, latlist, subsolarlon,subsolarlat,RA,dictoAF): #return affected frequencies 
                                                                           #for points given
    t = []
    AFlon = []
    AFlat = []
    subsolarcoords = (subsolarlat,subsolarlon)
    for lt,ln in zip(latlist,lonlist):
        MaxdistAF = dictoAF['5'][0]   ######Maximum distance of Affected Freqs
        dist = geopy.distance.distance((lt,ln),subsolarcoords).km
        AFlon.append(ln)
        AFlat.append(lt)
        if dist > MaxdistAF:
            t.append(0)
        else:
            for f in dictoAF:
                if dictoAF[f][0] != 0.:
                    if dist <= dictoAF[f][0] and dist > dictoAF[f][1]:
                        t.append(int(f))
                
    return AFlon,AFlat,t

def Drapmap3(flux,dt_object):#ploting DRAP with NOAA points
    lons = np.arange(-178,180,2)
    lats = np.arange(-89,91,2)
    
    lon = []
    lat=[]
    for n in lons:
        for t in lats:
            lon.append(n)
            lat.append(t)
    params = calc_param(flux,dt_object)
    RA =  params[2]['5'][0]  #[km]
    subslon = params[0]
    subslat = params[1]
    dictoAF = params[2]
    AFlon,AFlat,t=returnpointsAF3(lon,lat,subslon,subslat,RA,dictoAF )


    plt.figure(figsize=(6, 3))
    ax = plt.axes(projection=ccrs.PlateCarree(central_longitude=0.0))
    ax.set_extent([-180, 180, -90, 90])#, crs=ccrs.LambertCylindrical())
    plt.title(f'DRAP  flux={flux:.2e}  {dt_object.strftime("%Y-%m-%d %H:%M")}')
    ax.coastlines(resolution='110m')
    AF = ax.scatter(AFlon,AFlat,c=t, cmap="jet",vmin=0, vmax=35,alpha=0.3)#,transform=carree)#,transform=ccrs.PlateCarree())
    ax.scatter([subslon],[subslat],marker='*',color='orange',label='subsolar point')
    plt.colorbar(AF, label='HAF by 1dB Absorption [MHz]')
    plt.rcParams['figure.dpi'] = 200
    plt.tight_layout()
    plt.show()

    #plt.savefig(PLOT_FILE, dpi=120)
    #plt.close()
    #print(f"Gráfico guardado en {PLOT_FILE}")
        # Cambiar permisos para que Nginx pueda leer la imagen
    #os.chmod(PLOT_FILE, 0o644)
    #try:
    #    import pwd, grp
    #    uid = pwd.getpwnam('www-data').pw_uid
    #    gid = grp.getgrnam('www-data').gr_gid
    #    os.chown(PLOT_FILE, uid, gid)
    #except Exception:
    #    pass  # Si no existe www-data, ignorar

def main():
    timestamp_str, flux = parse_flux_file()
    if timestamp_str is None or flux is None:
        timestamp_str = DEFAULT_TIME
        flux = DEFAULT_FLUX
        print("Usando valores por defecto (sin datos previos)")

    try:
        dt = datetime.strptime(timestamp_str, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        dt = datetime.strptime(DEFAULT_TIME, "%Y-%m-%dT%H:%M:%SZ")
        print("Formato de tiempo no reconocido, usando valor dummy")
    
    Drapmap3(flux,dt)
if __name__ == "__main__":
    main()
