#!/usr/bin/python
# -*- coding: latin-1 -*-

##\file tidalWaterSound.py
##\brief A class holding functions to provide parameter changes to sound generating modules.
##\author Øyvind Brandtsegg

# Input parameters are waterLevel, waterSpeed, timeOfDay, timeOfYear, moonPhase
# Output parameters are sound type, and various PhiSem generator parameters.

import random

class TidalWaterSound:

    ## The constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        self.glissBaseSpeed = 0.018 # scale factor for mapping of waterSpeed to glissSpeed
        self.waterLevel = 0.5 # normalized 0 to 1
        self.waterSpeed = 0.5 # normalized 0 to 1
        self.waterDirection = 1 # 1 = Ingoing/Up, -1 = Outgoing/Down
        self.beadSize = 0.5
        self.density = 0.5
        self.decay = 0.5
        self.brightness = 0.5
        self.pitchSpread = 0.5
        self.deltaTimeBase = 20 # a normal delta time between events, could be modified by e.g. moonPhase and temperature
        self.deltaTimeMin = 2 # minimum delta time between events
        self.deltaNorm = 1.0    # multiplicator for self.deltaTimeBase
        self.deltaVariation = 0.8 # deviation from 

    ## Calculate the glissando speed for the Risset glissando in the Tidal Water Sound module in Csound
    #
    #  @param self The object pointer.
    #
    def getTwsFilterGlissSpeed(self):
        glissSpeed = self.waterSpeed * self.waterDirection * self.glissBaseSpeed * -1
        return glissSpeed
    
    ## Generate delta time and sound type for tidal wave
    #  physical percussion generator in csound.
    #  Extra parameters for the chosen sound type calculated in separate functions.
    #
    #  @param self The object pointer.
    #  @return <description of return>.
    #    
    def tidalPhiSemParameters(self):
        
        beadSize = self.beadSize
        density = self.density
        decay = self.decay
        brightness = self.brightness
        pitchSpread = self.pitchSpread
        deltaNorm = self.deltaNorm
        deltaVariation = self.deltaVariation

        parameters = self.beadsParameters(beadSize, density, decay, brightness, pitchSpread)

        deltaTime = self.getDeltaTime(deltaNorm, deltaVariation)

        return [deltaTime, parameters]
        
    
    ## Takes a normalized delta time parameter (0 - 1), and a delta time variation factor.
    #
    #  @param self The object pointer.
    #  @param deltaNorm <description of deltaNorm>
    #  @param deltaVariation <description of deltaVariation>
    #  @return Delta time in seconds
    #        
    def getDeltaTime(self, deltaNorm, deltaVariation):
        variation = deltaVariation * random.random()
        deltaTime = self.deltaTimeMin + ((deltaNorm*self.deltaTimeBase) * (1-variation))
        return deltaTime
        

    ## Calculate parameters for the bead wave generator.
    #  A mapping of input parameters to putput parameters.
    #
    #  @param self The object pointer.
    #  @param beadSize <description of beadSize>
    #  @param density <description of density>
    #  @param decay <description of decay>
    #  @param brightness <description of brightness>
    #  @param pitchSpread <description of pitchSpread>
    #  @return <description of return>
    #       
    def beadsParameters(self, beadSize, density, decay, brightness, pitchSpread):
        # static variables for this sound type
        minBeadDur = 0.1
        maxBeadDur = 1.0
        minBeads = 100
        maxBeads = 800
        minDensity = 0.01
        maxDensity = 1.0 
        minAmp = -20
        maxAmp = -13
        minDamp = 0.5      # lower damping gives longer sound
        maxDamp = 1.0
        # = tick duration
        # = numBeads, (more beads when small)

        minFreq = 200   # mimimum frequency of filter (grain pitch)
        maxFreq = 5500   # maximum frequency of filter (grain pitch)

        # parameter mapping, some parameters are mapped interdependently on other parameters
        # you have to read the mapping formulas for each parameter carefully to see how.
        # The intention of the mapping is to provide intuitive control (names and ranges),
        # and so that adjusting one parameter does not cause too much of an unexpected result in other parameters.
        numBeads = maxBeads - ((maxBeads-minBeads) * beadSize)
        beadDur = minBeadDur + ((maxBeadDur - minBeadDur) * pow(beadSize,2))
        numBeadsDensityMod = pow((1-(numBeads/maxBeads))+((1-beadSize)*0.5),2)
        density = (pow(density,2)*maxDensity*numBeadsDensityMod) + minDensity
        damp = maxDamp - ((maxDamp-minDamp) * pow(decay,3))
        # Brightness determines middle freq (freq2).
        # When pitchSpread is 0.0,
        # all 3 frequencies should have the same value.
        # With increasing pitchSpread, freq1 goes down towards minFreq and freq3 towards maxFreq
        freq2 = minFreq + ((maxFreq-minFreq) * pow(brightness,2))
        freq1 = freq2 - (((freq2-minFreq) * pitchSpread))*(1-(freq2/(maxFreq+1000)))
        freq3 = freq2 + ((freq2-freq1) * 1.5)
        if freq3 > maxFreq : freq3 = maxFreq 
        
        amp_dB = -14 
        return amp_dB, numBeads, beadDur, density, damp, freq1, freq2, freq3


    
        

