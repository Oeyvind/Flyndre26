#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file randPlayer.py
## \brief A simple composition module using precomposed rhythm patterns and a selection of sounds to create dynamically changing patterns
## \author Øyvind Brandtsegg

import os
import copy
import random

##  RandPlayer
#   This module generate events for a one-shot sample player, using precomposed rhythm patterns and a collection of sampled sounds.
#   The name stems from the rPlay module in the first version of ImproSculpt

class RandPlayer:    
    
    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        self.autoContinueFlag = 0
        self.soundList = []
        self.rhythmIntensity = 0 # used for selection of new rhythm patterns, normalized value in range 0.0 to 1.0
        self.rhythms = [
                        [[4,127],[2,60], [2,70],[2,90],[3,110],[12,100]],
                        [[4,127],[1,60], [3,70],[2,90],[3,110],[8,100]],
                        [[2,127],[2,60],[1,120],[3,90],[8,70]],
                        [[2,127],[2,60],[1,120],[3,90],[2,60],[2,80],[2,100],[4,115]],
                        [[1,127],[1,127],[0.5,127],[3.5,127],[6,70]],
                        [[1,127],[1,127],[0.5,40],[0.5,40],[1,70],[1,90],[1,110],[1,127]],
                        [[0.5,127],[0.5,90],[1,80],[2,60],[4,90]],
                        [[0.5,127],[0.5,30],[0.5,40],[0.5,50],[0.5,60],[0.5,70],[0.5,80],[0.5,90],[1,110],[3,60]],
                        [[0.25,127],[0.75,70],[4,70]],
                        [[0.25,127],[0.25,70],[0.5,70],[1,100],[0.25,90],[0.25,70],[4,70]],
                        [[0.125,50],[0.125,90],[0.75,120],[4,70]],
                        [[0.125,50],[0.125,90],[0.25,120],[0.125,90],[0.375,50],[0.125,110],[0.375,70],[0.25,90],[0.75,80],[4,70]],
                        [[0.0625,127],[0.0625,100],[0.125,90],[0.125,80],[0.0625,127],[0.0625,100],[0.125,90],[0.125,100],[0.125,110],[0.5,120]],
                        [[0.0625,127],[0.0625,100],[0.0625,100],[0.0625,100],[0.125,90],[0.0625,127],[0.0625,100],[0.0625,100],[0.0625,100],[0.125,80],[0.375,80],[2,20],[0.0625,127],[0.0625,100],[0.375,90],[0.5,20],[0.5,20],[4,70]]
                        ]
                        

        self.currentRhythm = []


    ## Search for all sound files in directory. Return a list of files
    #
    #  @param self The object pointer
    #
    def getSoundFileList(self):
        fileList = []
        files = os.listdir('samples/cuts')
        for f in files:
            if f.find('.wav') > 0:
                fileList.append(f)
        return fileList
        
    ## Get sample name, delta time and pan for next event in randPlayer
    #
    #  @param self The object pointer
    #
    def getRplayData(self):
        sampleName = self.soundList[int(random.random()*len(self.soundList))]
        pan = random.random()
        delta, velocity = self.getRhythm()
        return sampleName, delta, velocity, pan
        
    
    ## Get rhythm data (delta time and velocity) based on stored lists of rhythm patterns
    #
    #  @param self The object pointer
    #
    def getRhythm(self):
        if self.currentRhythm == []:
            select = (self.rhythmIntensity*random.random()*0.6)+(self.rhythmIntensity*0.45)
            #print 'randPlay rhytm select:', select
            if select > 1.0:
                select = 1.0
            #print 'rPlay getRhythm', select
            select = int(select*(len(self.rhythms)-1))
            self.currentRhythm = copy.copy(self.rhythms[select])
            #print 'rPlay rhythm:', self.currentRhythm
        delta, velocity = self.currentRhythm.pop(0)
        return delta, velocity

