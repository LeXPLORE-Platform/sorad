# -*- coding: utf-8 -*-
import os
import yaml
import configparser
from datetime import datetime, date, timedelta
from instruments import SoRad
from general.functions import logger

log = logger("scripts/logs/sorad")
log.initialise("Processing SoRad data")
params_file = "notes/lastupdated.ini"

log.begin_stage("Collecting inputs")
with open("scripts/input_python.yaml", "r") as f:
    directories = yaml.load(f, Loader=yaml.FullLoader)

for directory in directories.values():
    if not os.path.exists(directory):
        os.makedirs(directory)
log.end_stage()

log.begin_stage("Process time inputs")
params = configparser.ConfigParser()
params.read(params_file)
start_date = datetime.strptime(params['Updated']['datetime'], r"%Y-%m-%dT%H:%M:%SZ")
end_date = datetime.combine(date.today(), datetime.max.time())
log.info("Processing from last update at: {}".format(start_date), indent=1)
initial_day = start_date.date()
final_day = end_date.date()
assert final_day >= initial_day
days = (final_day - initial_day).days + 1
log.end_stage()

log.begin_stage("Processing data")
for i in range(days):
    this_day = initial_day + timedelta(days=i)
    datetime_i = datetime(this_day.year, this_day.month, this_day.day, 0, 0, 0)
    datetime_e = datetime(this_day.year, this_day.month, this_day.day, 23, 59, 59, 999999)

    if datetime_i < start_date:
        datetime_i = start_date
    if datetime_e > end_date:
        datetime_e = end_date

    for rrsalgorithm in ["3c", "fp"]:
        log.info("Processing data using {} Rrs algorithm on {}".format(rrsalgorithm, this_day))
        sensor = SoRad(log=log)
        if sensor.read_data(datetime_i, datetime_e, rrsalgorithm, plot=False):
            sensor.export(os.path.join(directories["Level1"], rrsalgorithm), "L1_LexploreSoRAD_" + rrsalgorithm,
                          output_period="daily")
log.end_stage()

log.begin_stage("Updating lastupdated file")
new_update = date.today().strftime(r"%Y-%m-%dT%H:%M:%SZ")
params['Updated']['datetime'] = new_update
with open(params_file, "w") as f:
    params.write(f)
log.end_stage()
