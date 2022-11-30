# -*- coding: utf-8 -*-
import os
import yaml
import configparser
from datetime import datetime, date
from instruments import SoRad
from general.functions import logger, files_in_directory

log = logger("scripts/logs/sorad")
log.initialise("Processing SoRad data")

log.begin_stage("Collecting inputs")
with open("scripts/input_python.yaml", "r") as f:
    directories = yaml.load(f, Loader=yaml.FullLoader)

for directory in directories.values():
    if not os.path.exists(directory):
        os.makedirs(directory)


params = configparser.ConfigParser()
params.read("notes/lastupdated.ini")
start_date = datetime.strptime(params['Updated']['datetime'], r"%Y-%m-%dT%H:%M:%SZ")
end_date = datetime.combine(date.today(), datetime.max.time())
log.info("Processing from last update at: {}".format(start_date), indent=1)

log.begin_stage("Processing data to L1")
sensor = SoRad(log=log)
if sensor.read_data(start_date, end_date):
    print("Read data")
