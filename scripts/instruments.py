# -*- coding: utf-8 -*-
import os
import math
import netCDF4
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta, timezone
from monda.sorad import access, plots, qc
from general.functions import GenericInstrument


class SoRad(GenericInstrument):
    def __init__(self, *args, **kwargs):
        super(SoRad, self).__init__(*args, **kwargs)
        self.general_attributes = {
            "institution": "Eawag",
            "source": "SoRad on the LéXPLORE platform",
            "references": "SoRad on the LéXPLORE platform",
            "history": "See history on Renku",
            "conventions": "CF 1.7",
            "comment": "SoRad Reflectance data from the LéXPLORE platform",
            "title": "LéXPLORE SoRad Station",
            "latitude": 47.5,
            "longitude": 6.67,
            "platform_id": "PML_SR004",
        }
        self.dimensions = {
            'time': {'dim_name': 'time', 'dim_size': None},
            'wavelength': {'dim_name': 'wavelength', 'dim_size': None}
        }
        self.variables = {
            'time': {'var_name': 'time', 'dim': ('time',), 'unit': 'seconds since 1970-01-01 00:00:00', 'long_name': 'time'},
            'downirr': {'var_name': 'downirr', 'dim': ('wavelength', 'time',), 'unit': 'W/(m2*nm)', 'longname': 'Downwelling irradiance'},
            'downrad': {'var_name': 'downrad', 'dim': ('wavelength', 'time',), 'unit': 'W/(m2*nm*sr)', 'longname': 'Downwelling radiance'},
            'uprad': {'var_name': 'uprad', 'dim': ('wavelength', 'time',), 'unit': 'W/(m2*nm*sr)', 'longname': 'Upwelling radiance'},
            'rsr': {'var_name': 'rsr', 'dim': ('wavelength', 'time',), 'unit': '1/sr', 'longname': 'Remote sensing reflectance'},
            'ld': {'var_name': 'ld', 'dim': ('time',), 'unit': 'LdS = 0, LdP = 1', 'longname': 'Ld selected sensor'},
            'lu': {'var_name': 'lu', 'dim': ('time',), 'unit': 'LuS = 0, LuP = 1', 'longname': 'Lu selected sensor'},
            'ed': {'var_name': 'ed', 'dim': ('time',), 'unit': 'EdF = 0, EdA = 1', 'longname': 'Ed selected sensor'},

        }

    def read_data(self, start_date, end_date):
        self.log.info("Reading data from {} to {}".format(start_date, end_date), 1)
        try:
            print("Reading Data")

            # choose 3c or fp as algorithm source in the layer name below
            response = access.get_wfs(platform=self.general_attributes["platform_id"],
                                      timewindow=(start_date, end_date),
                                      layer='rsg:sorad_public_view_3c_full',
                                      bbox=None)

            print(response['result'][0].keys())  # show all available fields

            time = [response['result'][i]['time'] for i in range(len(response['result']))]
            lat = np.array([response['result'][i]['lat'] for i in range(len(response['result']))])
            lon = np.array([response['result'][i]['lon'] for i in range(len(response['result']))])
            rel_view_az = np.array([response['result'][i]['rel_view_az'] for i in range(len(response['result']))])
            sample_uuid = np.array([response['result'][i]['sample_uuid'] for i in range(len(response['result']))])
            platform_id = np.array([response['result'][i]['platform_id'] for i in range(len(response['result']))])
            platform_uuid = np.array([response['result'][i]['platform_uuid'] for i in range(len(response['result']))])
            gps_speed = np.array([response['result'][i]['id'] for i in range(len(response['result']))])
            tilt_avg = np.array([response['result'][i]['tilt_avg'] for i in range(len(response['result']))])
            tilt_std = np.array([response['result'][i]['tilt_std'] for i in range(len(response['result']))])

            # define common wavelength grid for (ir)radiance data (these are provided at their native, sensor-specific resolution
            wl_out = np.arange(300, 1001, 1)
            ed = access.get_l1spectra(response, 'ed_',
                                      wl_out)  # # irradiance spectra in 2D matrix format: rows time index, columns wavelength
            ls = access.get_l1spectra(response, 'ls_', wl_out)
            lt = access.get_l1spectra(response, 'lt_', wl_out)

            rrswl = np.arange(response['result'][0]['c3_wl_grid'][0], response['result'][0]['c3_wl_grid'][1],
                              response['result'][0]['c3_wl_grid'][2])  # reconstruct wavelength grid for Rrs
            rrs = np.array([response['result'][i]['c3_rrs'][:] for i in
                            range(len(response['result']))])  # 2D matrix format: rows time index, columns wavelength

            print(rrs)

        except Exception as e:
            self.log.info("Failed to read data.", indent=1)
            raise e
        return True
