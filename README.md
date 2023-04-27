# LéXPLORE Solar-Tracking Radiometry platform Station

The Solar-Tracking Radiometry platform (So-Rad) is a low-power, low cost autonomous platform to obtain high-frequency water-leaving reflectance on the LéXPLORE platform.
Hyperspectral water-leaving reflectance is used to determine diagnostic features in water colour that can be associated with phytoplankton biomass, suspended solids and dissolved organic matter concentration.
Observing in situ reflectance with sensors on the So-Rad is used to validate satellite observations, particularly the performance of algorithms that separate atmospheric and water-leaving radiance, which have high uncertainty in optically complex waters such as coastal seas and inland waters. High-quality reference measurements are required, collected under optimal observation conditions (solar and viewing azimuth, sun elevation).

The Rrs spectra are available from two separate algorithms:
- Fingerprint (FP), Simis and Olsson 2013, RSE
- 3C, Groetsch et al. 2017, OE

## Citation

*** 
Include here a citation for the data such that other can use your data and cite it appropriately. 
***

## Sensors

***
SoRad Station

https://inflective-toucan-1852.dataplicity.io/status

Operation of radiometers for reflectance measurements, referenced by GPS location and time, and optionally including control of a stepper motor to control viewing geometry.

runs on a Raspberry Pi 3 Model B+
sqlite support to locally buffer records
Supports NMEA or UBlox-9 (including RTK-heading) positioning devices
Supports relative humidity and temperature sensors
Supports accelerometer for Tilt/Pitch/Roll registration
upload data on-the-fly to a remote Parseserver when connected to internet
support for TriOS RAMSES G1 and G2 sensors

Developed in project MONOCLE: Multiscale Observation Networks for Optical monitoring of Coastal waters, Lakes and Estuaries. This project has received funding from the European Union’s Horizon 2020 research and innovation programme under grant agreement No 776480

## Code

[![License: MIT][mit-by-shield]][mit-by]

**You need to have [git](https://git-scm.com/downloads) installed in order to successfully clone the repository.**

- Clone the repository to your local machine using the command: 

 `git clone https://renkulab.io/gitlab/lexplore/sorad.git`
 
 Note that the repository will be copied to your current working directory.

- Use Python 3 and install the requirements with:

 `pip install -r requirements.txt`

 The python version can be checked by running the command `python --version`. In case python is not installed or only an older version of it, it is recommend to install python through the anaconda distribution which can be downloaded [here](https://www.anaconda.com/products/individual). 

## Usage

### Process new data

In order to process new data locally on your machine the file path needs to be adapted to your local file system. The following steps are therefore necessary: 

- Edit the `scripts/input_batch.bat` file. Change all the directory paths to match your local file system. This file contains all the file paths necessary to launch the batch scripts `runfile.bat`.

- Edit the `scripts/input_python.py` file. Change all the directory paths to match your local file system. This file contains all the directories where the python script outputs data to.

To process new data, place the data in the input directory which you specified in the `scripts/input_batch.bat` file. Double-clicking on the `runfile.bat` file will automaticall process all the data in the input directory and store the output in the directories specified in the `scripts/input_python.py` file.

### Adapt/Extend data processing piepeline

The python script `scripts/main.py` defines the different processing steps while the python script `scripts/intruments.py` contains the python classes for the SoRAD data with all the corresponding class methods to process the data. To add a new processing or visualization step, a new class method can be created in the `instruments.py` file and the step can be added in `main.py` file. Both above mentioned python scripts are independent of the local file system.

## Data

### Access

Data for this repository is stored in a remote object store. In order to work with the data you need 
to run `scripts/download_remote_data.py`, this will syncronise the local `data` folder with the remote 
data folder on the server. 

### License

[![CC BY 4.0][cc-by-shield]][cc-by] 

This data is released under the Creative Commons license - Attribution - CC BY (https://creativecommons.org/licenses/by/4.0/). This license states that consumers ("Data Users" herein) may distribute, adapt, reuse, remix, and build upon this work, as long as they give appropriate credit, provide a link to the license, and indicate if changes were made.
 
The Data User has an ethical obligation to cite the data source (see the DOI number) in any publication or product that results from its use. Communication, collaboration, or co-authorship (as appropriate) with the creators of this data package is encouraged. 
 
Extensive efforts are made to ensure that online data are accurate and up to date, but the authors will not take responsibility for any errors that may exist in data provided online. Furthermore, the Data User assumes all responsibility for errors in analysis or judgment resulting from use of the data. The Data User is urged to contact the authors of the data if any questions about methodology or results occur. 



### Data Structure

The data can be found in the folder `data`. The data is structured as follows:

- **Level 1**: Data is converted to NetCDF and quality assurance is applied. Quality flag "1" indicates that the data point didn't pass the quality checks and further investigation is needed, quality flag "0" indicates that the data has passed the quality assurance check. Do not forget to apply the quality check mask when analysing the data.

## Quality assurance

Quality assurance is computed using the [monda](https://pypi.org/project/monda/0.2.0/) package. 

## Collaborators

- **Concept, finances, project management** Damien Bouffard, Jean Guillard, Bas Ibelings, Natacha Pasche, Marie-Elodie Perga, Alfred Wüest   
- **Installation, maintenance, data collection** Aurélien Ballu, Guillaume Cunillera, Roxane Fillion, Matteo Gios, Sébastien Lavanchy, Floreana Miesen, Michael Plüss, Philippe Quetin 
- **Data pipeline** James Runnalls
- **Data review** Daniel Odermatt
- **Contact tech** Sébastien Lavanchy, sebastien.lavanchy@epfl.ch 
- **Contact science** Daniel Odermatt. daniel.odermatt@eawag.ch

[cc-by]: http://creativecommons.org/licenses/by/4.0/
[cc-by-shield]: https://img.shields.io/badge/License-CC%20BY%204.0-g.svg?label=Data%20License
[mit-by]: https://opensource.org/licenses/MIT
[mit-by-shield]: https://img.shields.io/badge/License-MIT-g.svg?label=Code%20License

