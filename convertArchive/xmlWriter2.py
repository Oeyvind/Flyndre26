#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file xmlWriter2.py
## \brief Update an xml file with the contents of the archive
## \author Øyvind Brandtsegg

import re
import time

## The XML writer control class
#
class XmlWriter2:
    
    ## Class constructor.
    #
    #   @param self The object pointer.
    #
    def __init__(self):
        self.getInt = getInt = re.compile('(?P<int>\d*)') # find all integers in string
        print 'XmlWriter class inited'


    # Update the file archive.xml with new mp3 file 
    #
    #   @param self The object pointer.
    #
    def makeXmlFile(self, xmlFile, samplefile):
        # set the info to be written to file
        soundFile = samplefile + '.mp3'
        sensorFile = samplefile + '.xml'
        # find the date of the file creation, using integers that are part of the filename. Example filename : "FlyndraOutput_2006_7_27_15_34"
        t = self.getInt.findall(samplefile)
        t1 = []
        for item in t:
            try:
                t1.append(int(item))
            except:
                pass
        # append zeroes to make a list of 9 items, to pass to time.mktime()
        for i in range(4):
            t1.append(0)
        fileDate = time.strftime("%a, %d %b %Y %H:%M:%S +0000", time.gmtime(time.mktime(t1)))
        # test if the file excists
        try:
            test = open(xmlFile, 'r')
            filexist = 1
        except:
            filexist = 0
        if filexist == 0:
            xFile = open(xmlFile, 'w')
            month = xmlFile[:-4] # get rid of the .xml extension
            xFile.write('<?xml version="1.0" encoding="utf-8"?>\n')
            xFile.write('<archive>\n')
            xFile.write('   <title>Soundsculptur Flyndre - sound %s</title>\n' %month)
            xFile.write('   <description>Soundfile and sensor archive from Flyndre soundsculpture.</description>\n')
            xFile.write('   <link>http://www.flyndresang.no/arkiv/</link>\n')
            xFile.write('   <lastBuildDate>%s</lastBuildDate>\n' %(time.strftime("%a, %d %b %Y %H:%M:%S +0000", time.gmtime())))
            xFile.write('   <entry>\n')
            xFile.write('       <date>%s</date>\n'%fileDate)
            xFile.write('       <sensorData>%s</sensorData>\n'%sensorFile)
            xFile.write('       <soundFile>%s</soundFile>\n'%soundFile)
            xFile.write('   </entry>\n')
            xFile.write('</archive>\n')
            xFile.close()
            print 'XML file creation ok'
        else:
            xFile = open(xmlFile, 'r+')
            newFile = []
            # insert a new <entry> and update <lastBuildDate>
            for line in xFile:
                #print 'debug******************:', line
                if 'lastBuildDate' in line:
                    #print 'debug******************:lastbuild'
                    newFile.append('   <lastBuildDate>%s</lastBuildDate>\n' %(time.strftime("%a, %d %b %Y %H:%M:%S +0000", time.gmtime())))
                elif '/archive' in line:
                    #print 'debug******************:/archive'
                    newFile.append('   <entry>\n')
                    newFile.append('       <date>%s</date>\n'%fileDate)
                    newFile.append('       <sensorData>%s</sensorData>\n'%sensorFile)
                    newFile.append('       <soundFile>%s</soundFile>\n'%soundFile)
                    newFile.append('   </entry>\n')
                    newFile.append('</archive>\n')
                else:
                    newFile.append(line)
            xFile.close()
            xFile = open(xmlFile, 'w')
            for line in newFile:
                xFile.write(line)
            xFile.close()
            print 'XML file update ok'                                    


# test
#xw = XmlWriter()
#xw.makeXmlFile()
