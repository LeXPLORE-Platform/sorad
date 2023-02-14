# -*- coding: utf-8 -*-
import numpy as np
from monda.sorad import access


def time_wavelength_qa(length, qa):
    out = np.ones([len(qa), length])
    for i in range(length):
        out[:, i] = qa
    return out


def unpack_response(response, rrsalgorithm, wl_out):
    """
    Unpack the WFS response
    """
    time = [response['result'][i]['time'].timestamp() for i in range(len(response['result']))]
    lat = np.array([response['result'][i]['lat'] for i in range(len(response['result']))])
    lon = np.array([response['result'][i]['lon'] for i in range(len(response['result']))])
    rel_view_az = np.array([response['result'][i]['rel_view_az'] for i in range(len(response['result']))])
    sample_uuid = np.array([response['result'][i]['sample_uuid'] for i in range(len(response['result']))])
    platform_id = np.array([response['result'][i]['platform_id'] for i in range(len(response['result']))])
    platform_uuid = np.array([response['result'][i]['platform_uuid'] for i in range(len(response['result']))])
    gps_speed = np.array([response['result'][i]['id'] for i in range(len(response['result']))])
    tilt_avg = np.array([response['result'][i]['tilt_avg'] for i in range(len(response['result']))])
    tilt_std = np.array([response['result'][i]['tilt_std'] for i in range(len(response['result']))])

    ed = access.get_l1spectra(response, 'ed_',
                              wl_out)  # # irradiance spectra in 2D matrix format: rows time index, columns wavelength
    ls = access.get_l1spectra(response, 'ls_', wl_out)
    lt = access.get_l1spectra(response, 'lt_', wl_out)

    if rrsalgorithm == '3c':
        rrswl = np.arange(response['result'][0]['c3_wl_grid'][0], response['result'][0]['c3_wl_grid'][1],
                          response['result'][0]['c3_wl_grid'][2])  # reconstruct wavelength grid for Rrs
        rrs = np.array([response['result'][i]['c3_rrs'][:] for i in
                        range(len(response['result']))])  # 2D matrix format: rows time index, columns wavelength

    elif rrsalgorithm == 'fp':
        rrswl = np.arange(response['result'][0]['wl_grid'][0], response['result'][0]['wl_grid'][1] - 1,
                          response['result'][0]['wl_grid'][2])  # reconstruct wavelength grid for Rrs
        rrs_ = np.array([response['result'][i]['rrs'][:] for i in range(
            len(response['result']))])  # rrs spectra 2D matrix format: rows time index, columns wavelength
        offset = np.array([response['result'][i]['nir_offset'] for i in range(len(response['result']))])
        rrs = np.array([rrs_[i, :] - np.ones(len(rrswl)) * offset[i] for i in
                        range(len(rrs_))])  # spectral offset (applied as default definition of FP rrs)

    spec_matrix = np.nan * np.ones([len(response['result']), len(wl_out)])
    i = 0
    for i, res in enumerate(response['result']):
        spec_matrix[i, :] = np.interp(wl_out, rrswl, rrs[i, :])  # interpolate to common wavelength grid

    rrs = spec_matrix
    rrswl = wl_out

    return rrswl, time, lat, lon, rel_view_az, ed, ls, lt, rrs, sample_uuid, platform_id, platform_uuid, gps_speed, tilt_avg, tilt_std



