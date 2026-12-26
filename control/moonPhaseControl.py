#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file moonPhaseControl.py
## \brief Reads a file with date and time for moon phases and reports the current phase position (in %) and flow direction (Waxing/Waning)
## \author Øyvind Brandtsegg

import re
import time
import copy

## The Moon phase control class
#
class MoonPhaseControl:
    
    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        self.moonData = []
        
    ## Read the file containing a list of datetimes moon phases
    #
    #  @param self The object pointer.
    #  
    def readMoonPhaseFile(self):
        # example line of moon phase data: nm 2006 06  25 16 05   fq 2006 07   3 16 37   fm 2006 07  11  3 02   lq 2006 07  17 19 13 
        # the format is : mQuarter, year, month, day, minute (mQuarter is nm, fq, fm, or lq. new moon, first quarter, full moon, last quarter)
        moonfile = open('control/maanefaser.txt')
        getData = re.compile('(?P<int>\d{1,4}|nm|fm)')
        for line in moonfile:
            if line[0:4] != 'nm 2':
                continue # process only lines containing phase data
            alist = getData.findall(line) #findall returns a list of four (quarter) phases and the datatime for each
            if len(alist) != 12:
                print '******* WARNING: something wrong with moonphase list format **********'
            for i in range(2):
                aPhase = alist[0:6]
                del alist[0:6]
                phase = aPhase.pop(0) # rotate so that phase name is last instead of first
                for i in range(5): # convert date and time from string to integers
                    aPhase[i] = int(aPhase[i])
                aPhase.append(phase)
                self.moonData.append(aPhase)
        print 'moonPhaseControl: phaseData ready'

    ## Returns the direction (Waxing/Waning), the percentage of visible moon, and the position in time passed since the last phase
    # 
    #  @param self The object pointer.
    #
    def getPhaseData(self):
        thisMinute = list(time.localtime()[:5])
        nextPhase = None
        for item in self.moonData:
            if nextPhase == None:
                if item[:5] > thisMinute:
                    nextPhase = copy.copy(item)
                    #print 'nextPhase', nextPhase
        previousPhase = copy.copy(self.moonData[self.moonData.index(nextPhase)-1])
        # find the direction of the moon phase flow, based on the next phase "destination" (fm or nm)
        destination = nextPhase[-1]
        if destination == 'fm':
            direction = 'Waxing'
        else:
            direction = 'Waning'
        nextPhase.pop(-1)
        previousPhase.pop(-1)
        for i in range(4):
            nextPhase.append(0)
            previousPhase.append(0)
        nextTime = time.mktime(tuple(nextPhase))
        previousTime = time.mktime(tuple(previousPhase))
        timeSpan = nextTime - previousTime
        position = (time.mktime(time.localtime()) - previousTime) / timeSpan
        # truncate position value to 0 to 1 range, it could go slightly out of range because of rounding errors
        if position > 1.0: position = 1.0
        if position < 0.0: position = 0.0
        if direction == 'Waxing':
            illuminated = position
            moonphase = position*0.5 
        else:
            illuminated = 1-position
            moonphase = 0.5+(position*0.5) 
        #print 'moonPhaseData: mpdi', moonphase, position, direction, illuminated
        return moonphase, illuminated

# test
if __name__ == '__main__':
    mp = MoonPhaseControl()
    mp.readMoonPhaseFile()
    print mp.getPhaseData()