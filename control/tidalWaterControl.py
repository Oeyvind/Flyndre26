#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file tidalWaterControl.py
## \brief Reads a file with tidal water flow times and reports the current water level and flow direction
## \author Øyvind Brandtsegg

import re
import time
import copy

## The Tidal water control class
#
class TidalWaterControl:
    
    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        self.tidalData = []
        self.localAdjust = -160 # number of minutes to add to the time reading, to compensate for difference between predicted time for the Tide and actual time at Inderoy
        
    ## Read the file containing a list of datetimes for high and low tides
    #
    #  @param self The object pointer.
    #  
    def readTidalFile(self):
        # example line of tidal water data: 01.05.2006 01:33 HV
        # the format is : day, month, year, hour, minute, HighLow (HV is High, LV is Low)                                                      
        tidalfile = open('control/tidevannstabell.txt')
        getData = re.compile('(?P<int>\d{2,4}|HV|LV)') 
        now =time.time()
        #today = list(time.localtime()[:3])
        #yesterday = list(time.localtime(now-86400)[:3])   # 86400 is the number of seconds in 24 hours
        #tomorrow = list(time.localtime(now+86400)[:3])
        for line in tidalfile:
            alist = getData.findall(line) #findall returns a list of [dd,mm,yyyy,hh,mm,VV]
            if len(alist) == 6:
                # change the order of the elements in the list to fit the format [yyyy,mm,dd,hh,mm, VV]
                alistF = [int(alist[2]), int(alist[1]), int(alist[0]), int(alist[3]), int(alist[4]), alist[5]]
                # this optimisation removed in favor of being able to run the application for several days without rebooting
                # discard all entries other than those for today, yesterday and tomorrow (optimized list search, as this list might be queried at regular intervals)
                #if (alistF[:3] == today) or (alistF[:3] == yesterday) or (alistF[:3] == tomorrow):
                #    self.tidalData.append(alistF)
                
                self.tidalData.append(alistF) # non-optimized tidal data list, contains data for 10 years
        self.tidalData.sort()
        #print 'tidalWaterControl: tidalData = ', self.tidalData
        print 'tidalWaterControl: tidalData ready'

    ## Returns the water level and flow direction (up/down) at the time the method is called
    # 
    #  @param self The object pointer.
    #
    def getTidalData(self):
        thisMinute = list(time.localtime(time.time()+(self.localAdjust*60))[:5])
        #print 'thisMinute', thisMinute
        nextTide = None
        for item in self.tidalData:
            if nextTide == None:
                if item[:5] > thisMinute:
                    nextTide = copy.copy(item)
                    #print 'nextTide', nextTide
        previousTide = copy.copy(self.tidalData[self.tidalData.index(nextTide)-1])
        #print 'previousTide', previousTide
        # find the direction of the water flow, based on the next tide "destination" (HV or LV)
        destination = nextTide[-1]
        if destination == 'HV':
            direction = 'Up'
        else:
            direction = 'Down'
        nextTide.pop(-1)
        previousTide.pop(-1)
        for i in range(0,3):
            nextTide.append(0)
            previousTide.append(0)
        nextTide.append(-1)     # no daylight saving in the tidal water calculations
        previousTide.append(-1)
        nextTime = time.mktime(tuple(nextTide))
        previousTime = time.mktime(tuple(previousTide))
        timeSpan = nextTime - previousTime
        position = (time.mktime(time.localtime(time.time()+(self.localAdjust*60))) - previousTime) / timeSpan
        #get water speed and level
        wLevel = self.getWaterLevel(position, direction)
        wSpeed = self.getWaterSpeed(position)
        return position, direction, wLevel, wSpeed


    ## Estimate the water running speed based upon the position in a tidal water cycle
    # 
    #  @param self The object pointer.
    #  @param position The normalized position in a phase of the tidal water oscillation, one phase is "upgoing" and the other phase is "downgoing"
    #
    def getWaterSpeed(self, position):
        wSpeed = 1-(abs(1-(position * 2)))
        return wSpeed
    
    ## Estimate the water level based upon the position and direction in a tidal water cycle
    # 
    #  @param self The object pointer.
    #  @param position The normalized position in a phase of the tidal water oscillation, one phase is "upgoing" and the other phase is "downgoing"
    #  @param direction The direction of the water flow, "Up" or "Down"
    #
    def getWaterLevel(self, position, direction):
        if direction == "Up":
            wLevel = position
        else:
            wLevel = 1-position
        return wLevel
        
# test
if __name__ == '__main__':
    t = TidalWaterControl()
    t.readTidalFile()
    print t.getTidalData()