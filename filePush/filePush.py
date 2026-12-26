#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file filePush.py
## \brief Main executable file of the program
##
## \mainpage File Push
## To be used in the Flyndre installation.
## This application copies the file sensorData.xml from the composition machine to the streaming server,
## It will also move all (xml and wav) archive sample files from the composition machine to the streaming server.
##
## \section overview Overview 
## <placeholder>
##
## \section what What is it?
## <placeholder>
##
## \section motivation Motivation
## <placeholder>


import os
import shutil

pathToStreamingServer = '//flyndrestim.itea.ntnu.no/e$'
compositionMainDir = '../'


files = os.listdir(compositionMainDir)
moveFiles = []

# find wav and xml files containing FlyndraOutput
for f in files:
    if (f.find('.mp3') > -1) and (f.find('FlyndraOutput') > -1):
        moveFiles.append(f)
    if (f.find('.xml') > -1) and (f.find('FlyndraOutput') > -1):
        moveFiles.append(f)
                    
# move files                
for f in moveFiles:
    shutil.move(compositionMainDir + f, pathToStreamingServer + '/' + f)
#os.system('del %s.wav' %f) # delete the wav file after processing

# copy file sensorData.xml
shutil.copyfile(compositionMainDir + 'sensorData.xml', pathToStreamingServer + '/sensorData.xml')

for f in files:
    if (f.find('archive') > -1):
        print 'archive copied'
        shutil.copyfile(compositionMainDir + f, pathToStreamingServer + '/' + f)

print 'done'
