#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file convertArchive.py
## \brief Main executable file of the program
##
## \mainpage Convert Archive
## This application convert all wav files in directory to mp3 and update the file archive.xml accordingly
## There should be one archive file for every month, with a name that reflects the month e.g. "archive_2006_July.xml"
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
import time
import xmlWriter2
xmlWrite = xmlWriter2.XmlWriter2()

files = os.listdir('')
archiveFile = 'archive ' + time.strftime("%Y_%m", time.gmtime()) + '.xml'
wavfiles = []

# find wav files that contains FlyndraOutput
for f in files:
    if (f.find('.wav') > -1) and (f.find('FlyndraOutput') > -1):
        wavfiles.append(f)
                
# convert to mp3                
for f in wavfiles:
    f = f[:-4] # get rid of wav extension
    print '*********** converting %s to mp3' %f
    os.system('lame3961\\lame -h -v -b 112 -V 1 %s.wav %s.mp3'%(f,f))
    xmlWrite.makeXmlFile(archiveFile, f)
    os.system('del %s.wav' %f) # delete the wav file after processing

# update XML file
print 'done'
