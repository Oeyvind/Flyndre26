#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file xmlWriter.py
## \brief Exports an XML file with the current sensor values. The term 'Sensor values' includes all input parameter to the Flyndre installation.
## \author Øyvind Brandtsegg

import re
import time

## The XML writer control class
#
class XmlWriter:
	
	## Class constructor.
	#
	#	@param self The object pointer.
	#
	def __init__(self):
		self.moonPhase = 0
		self.moonIlluminated = 0
		self.temperature = 0
		self.temperatureAverage = 0
		self.lightIntensity = 0
		self.lightAverage = 0
		self.waterLevel = 0
		self.waterSpeed = 0
		self.waterDirection = 1

	# Make an XML file formatted with the current sensor values, overwrite any excisting file
	#
	#	@param self The object pointer.
	#
	def makeXmlFile(self, filename):
            try:
		xFile = open(filename, 'w+')
		xFile.write('<?xml version="1.0" encoding="utf-8"?>\n')
		xFile.write('<datastream>\n')
		xFile.write('	<title>Flyndra - sensorer</title>\n')
		xFile.write('	<description>Sensor data from Flyndre soundsculpture.</description>\n')
		xFile.write('	<link>http://www.flyndresang.no/</link>\n')
		xFile.write('	<lastBuildDate>%s</lastBuildDate>\n' %(time.strftime("%a, %d %b %Y %H:%M:%S +0000", time.gmtime())))
		xFile.write('	<sensor>\n')
		xFile.write('	<title>MoonPhase</title>\n')
		xFile.write('		<rangeMin>0.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.moonPhase)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>MoonIlluminated</title>\n')
		xFile.write('		<rangeMin>0.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.moonIlluminated)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>Temperature</title>\n')
		xFile.write('		<rangeMin>-20.0000</rangeMin>\n')
		xFile.write('		<rangeMax>50.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.temperature)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>TemperatureAverage</title>\n')
		xFile.write('		<rangeMin>0.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.temperatureAverage)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>LightIntensity</title>\n')
		xFile.write('		<rangeMin>0.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.lightIntensity)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>LightAverage</title>\n')
		xFile.write('		<rangeMin>0.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.lightAverage)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>WaterLevel</title>\n')
		xFile.write('		<rangeMin>0.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.waterLevel)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>WaterSpeed</title>\n')
		xFile.write('		<rangeMin>0.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.waterSpeed)
		xFile.write('	</sensor>\n')
		xFile.write('	<sensor>\n')
		xFile.write('		<title>WaterDirection</title>\n')
		xFile.write('		<rangeMin>-1.0000</rangeMin>\n')
		xFile.write('		<rangeMax>1.0000</rangeMax>\n')
		xFile.write('		<value>%f</value>\n' %self.waterDirection)
		xFile.write('	</sensor>\n')
		xFile.write('</datastream>\n')
		xFile.close()
		#print 'XML file write ok'
            except:
                    print ' *** *** *** warning: sensorData.xml not updated *** *** *** '


# test
#xw = XmlWriter()
#xw.makeXmlFile()
