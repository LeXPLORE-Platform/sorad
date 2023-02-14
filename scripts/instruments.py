# -*- coding: utf-8 -*-
import os
import math
import netCDF4
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime, timedelta, timezone
from monda.sorad import access, plots
import monda.sorad.qc.sorad_qc as qc
from functions import unpack_response, time_wavelength_qa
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
            'wavelength': {'var_name': 'wavelength', 'dim': ('wavelength',), 'unit': 'nm', 'long_name': 'wavelength'},
            'lat': {'var_name': 'lat', 'dim': ('time',), 'unit': 'deg', 'long_name': 'Latitude'},
            'lng': {'var_name': 'lng', 'dim': ('time',), 'unit': 'deg', 'long_name': 'Longitude'},
            'gps_speed': {'var_name': 'gps_speed', 'dim': ('time',), 'unit': 'm/s', 'long_name': 'Speed from GPS'},
            'tilt_avg': {'var_name': 'tilt_avg', 'dim': ('time',), 'unit': 'deg', 'long_name': 'Average sensor tilt'},
            'tilt_std': {'var_name': 'tilt_std', 'dim': ('time',), 'unit': 'deg', 'long_name': 'Standard deviation of sensor tilt'},
            'rel_view_az': {'var_name': 'rel_view_az', 'dim': ('time',), 'unit': '', 'long_name': 'rel_view_az'},
            'rrs': {'var_name': 'rrs', 'dim': ('wavelength', 'time',), 'unit': 'sr-1', 'long_name': 'Remote sensing reflectance'},
            'lt': {'var_name': 'lt', 'dim': ('wavelength', 'time',), 'unit': 'mW m-2 sr-1 nm-1', 'long_name': 'Lt'},
            'ls': {'var_name': 'ls', 'dim': ('wavelength', 'time',), 'unit': 'mW m-2 sr-1 nm-1', 'long_name': 'Ls'},
            'ed': {'var_name': 'ed', 'dim': ('wavelength', 'time',), 'unit': 'mW m-2 nm-1', 'long_name': 'Ed'},
            'rrs_qual': {'var_name': 'rrs_qual', 'dim': ('wavelength', 'time',), 'unit': '0 = nothing to report, 1 = more investigation', 'long_name': 'rrs_qual'},
            'lt_qual': {'var_name': 'lt_qual', 'dim': ('wavelength', 'time',), 'unit': '0 = nothing to report, 1 = more investigation', 'long_name': 'lt_qual'},
            'ls_qual': {'var_name': 'ls_qual', 'dim': ('wavelength', 'time',), 'unit': '0 = nothing to report, 1 = more investigation', 'long_name': 'ls_qual'},
            'ed_qual': {'var_name': 'ed_qual', 'dim': ('wavelength', 'time',), 'unit': '0 = nothing to report, 1 = more investigation', 'long_name': 'ed_qual'},
        }

    def read_data(self, start_date, end_date, rrsalgorithm, plot=False):
        self.log.info("Reading data from PML Geoserver {} to {}".format(start_date, end_date), 1)
        try:
            response = access.get_wfs(platform=self.general_attributes["platform_id"],
                                      timewindow=(start_date, end_date),
                                      layer='rsg:sorad_public_view_{}_full'.format(rrsalgorithm),
                                      bbox=None)
            self.log.info("{} feature received".format(response['length']), 2)
            if response['length'] == 0:
                return False

            file_id = f"{start_date.strftime('%Y-%m-%d')}_{rrsalgorithm.upper()}"

            wl_output = np.arange(300, 1001, 1)
            rrswl, time, lat, lon, rel_view_az, \
                ed, ls, lt, rrs, \
                sample_uuids, platform_ids, platform_uuids, \
                gps_speeds, tilt_avgs, tilt_stds = unpack_response(response, rrsalgorithm, wl_output)

            self.log.info("Applying manufacturer recommended quality assurance", 2)

            q_lt_ed = qc.qc_lt_ed_filter(ed, lt, time, wl_output, threshold=0.020)  # lt/Ed ratio (glint) filtering
            q_ed = qc.qc_ed_filter(ed, min_ed_threshold=500)  # filters on ed and ls anomalies
            q_ls = qc.qc_ls_filter(ls, wl_output, threshold=1)
            q_rad = qc.combined_filter(qc.combined_filter(q_lt_ed, q_ed), q_ls)  # combined `radiometric' qc mask

            # Step (ii)  addtional qc metrics that apply to Rrs spectrum
            q_ss = qc.qc_SS_NIR_filter(rrswl, rrs, upperthreshold=3, lowerthreshold=0.5)  # similarity spectrum
            q_maxrange = qc.qc_rrs_maxrange(rrs, upperthreshold=0.1,
                                            lowerthreshold=0.00)  # filters on max and min rrs
            q_min = qc.qc_rrs_min(rrs, rrswl)

            # (3c) algorithmic qc filters specfic to 3C (rmsd or termination at rho bounds)
            if rrsalgorithm == '3c':
                rmsd_3c = np.array([response['result'][i]['c3_rmsd'] for i in
                                    range(len(response['result']))])  # rmsd values used in 3C residual filter
                rho_ds = np.array(
                    [response['result'][i]['c3_rho_ds'] for i in range(len(response['result']))])  # rho factors
                rho_dd = np.array([response['result'][i]['c3_rho_dd'] for i in range(len(response['result']))])
                rho_s = np.array([response['result'][i]['c3_rho_s'] for i in range(len(response['result']))])
                q_rho = qc.qc_3c_rho_filter(rho_ds, rho_dd, rho_s, upperbound=0.1)
                q_rad_resid = qc.qc_3cresidual(q_rad, rmsd_3c, tol=1.5)
                q_rad_3c = qc.combined_filter(q_rho, q_rad_resid)

            if rrsalgorithm == '3c':
                q_rad_rrs = qc.combined_filter(q_rad_3c, qc.combined_filter(q_min, (qc.combined_filter(q_ss,
                                                                                                       q_maxrange))))  # recommended rrs qc mask for 3C method (combines step (i), (ii) and (iii) QC)
            elif rrsalgorithm == 'fp':
                q_rad_rrs = qc.combined_filter(q_rad,
                                               qc.combined_filter(q_min, (qc.combined_filter(q_ss, q_maxrange))))

            if plots:
                plots.plot_ed_ls_lt(ed, ls, lt, time, wl_output, file_id, "plots")
                if rrsalgorithm == 'fp':
                    plots.plot_rrs_qc_fp(rrs, time, rrswl, q_rad, q_rad_rrs, file_id, "plots")
                elif rrsalgorithm == '3c':
                    plots.plot_rrs_qc_3c(rrs, time, rrswl, q_rad, q_rad_3c, q_rad_rrs, file_id, "plots")

            rrs_qual = time_wavelength_qa(len(wl_output), q_rad_rrs).T
            rad_qual = time_wavelength_qa(len(wl_output), q_rad).T

            self.data["time"] = np.array(time)
            self.data["wavelength"] = np.array(wl_output)
            self.data["lat"] = np.array(lat)
            self.data["lng"] = np.array(lon)
            self.data["gps_speed"] = np.array(gps_speeds)
            self.data["tilt_avg"] = np.array(tilt_avgs)
            self.data["tilt_std"] = np.array(tilt_stds)
            self.data["rel_view_az"] = np.array(rel_view_az)
            self.data["rrs"] = rrs.T
            self.data["lt"] = lt.T
            self.data["ls"] = ls.T
            self.data["ed"] = ed.T
            self.data["rrs_qual"] = rrs_qual
            self.data["lt_qual"] = rad_qual
            self.data["ls_qual"] = rad_qual
            self.data["ed_qual"] = rad_qual
        except Exception as e:
            self.log.info("Failed to read data.", indent=1)
            raise e
        return True
