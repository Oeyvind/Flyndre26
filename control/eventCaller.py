#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file eventCaller.py
## \brief Handles all communication between user interface and control logic.
## \author Øyvind Brandtsegg

import time
import threading

# eventCaller instantiates the Csound engine.
from csnd import *

from cs.messages import *
from cs.csModule import *
from sensorInterface import *
from util.listOperations import *

from theTime import *
from comp.markovMelody import *
from comp.intervalMelody import *
from comp.tidalWaterSound import *
from comp.cloudPlayer import *
from tidalWaterControl import *
from moonPhaseControl import *
from comp.randPlayer import *
from xmlWriter import *

## This is the most important control module.
#
#  This class instantiates Csound, and several other classes. All events from the user interface(s) are sent here. 
#  All events from the timed queue are processed here. EventCaller also communicates with the compositional logic, 
#  and Csound through cs.messages.
#
class EventCaller:
    
    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        
        # Create an instance of the CppSound class.
        self.csound = CppSound()

        # Enables Python message callback from Csound.
        #self.csound.setPythonMessageCallback()
        
        # set the parameters for the csound command line 
        csoundCommandline = "csound -b800 -B1600 -d -odac1 -m0 -+rtaudio=pa --expression-opt temp.orc temp.sco"
        
        # Create the Csound thread
        self.csRoutine = CsoundRoutine(self.csound, csoundCommandline)

        self.performanceThread = self.csRoutine.performanceThread
        # Create an instance of cs messages
        self.csMessages = CsoundMessages(self.csound, self.performanceThread)

        # pointer to the sensor interface instance
        self.sensorInterface = "instance of sensorInterface"
    

        # Composition-specific variables that really shouldn't be here. Not fixed yet.
        self.autoPhiSemTrig = 0
        self.instrumentDict = {'Sviolin' : 1013, 
                               'Ssynth' : 1012, 
                               'fofVoice' : 1007, 
                               'fofZyne' : 1004, 
                               'Vib' : 1005, 
                               'Marimba' : 1006, 
                               'SinFM' : 1002, 
                               'Fof1' : 1003, 
                               'Mflute' : 1016, 
                               'Mchoir' : 1018, 
                               'Mboys' : 1019, 
                               'Mstrings' : 1020, 
                               '---' : 1007 }
        self.autoChorale = [0,0,0,0,0] # used to set "auto continue" for each voice
        self.oldAutoChorale = [0,0,0,0,0] # init to copy of the above
        self.ruleChoraleInstrumentsInVoices = [0,0,0,0,0] # Keep track of which instruments plays in each voice
                                                          # An active voice has a string containing an instrument number, inactive voices has zero
        # a list of instrument numbers to be used for ruleChorale
        # this is modified at runtime via gui or automatic process
        self.ruleChoraleInstrument = [1007, 1008, 1009, 1010, 1011, 1012]
        # for partikkelCloud player
        self.baseList = [] # list of basic cloud presets for this tidal cycle
        self.addPresetList = [] # list of additional cloud presets available
        presetListFile = open('cloudPresetList.txt', 'r+') # read the presets used before quitting the application the last time
        for line in presetListFile:
            line = line[:-1] # get rid of newline character
            if line != '':
                self.addPresetList.append(line)
            else:
                print '****** debug: empty string in saved cloudPresetList.txt skipped when loading'
        print 'cloudPresetList.txt read into eventCaller.addPresetList ', self.addPresetList
        presetListFile.close()
        self.cloudSequenceList = []

        # for automatic starting and stopping ov composition modules
        self.modulesActiveList = ['none', 'none', 'none', 'none'] # list of currently active modules, in order [master, secondary, ...additionals]
        self.moduleScoreList = [[0,'ruleChorale'], [0, 'tws'], [0, 'partikkelCloud'], [0, 'randPlay']]
        self.previousMasterModule = 'partikkelCloud'
        self.updateModulesActiveFlag = 1 # flag for updating the modules active or not, auto set every 4 minutes    

        # flag to determine if an audioWriteToDisk event is pending
        # audioWriteToDisk is used to write a sample of the applications audio output to disk at random intervals
        self.audioWriteToDiskPending = 0
              
        # flag for init time mapping done
        self.mappingInitialized = 0

        # Instantiate the timed events class
        self.theTime = TheTime(self)
        self.theTimeSeconds = TheTime(self, 60) # a separate timer with tempo = 60 bpm always

        # Create an instance of the TidalWaterSound class.
        self.tws = TidalWaterSound()
        # Create an instance of the TidalWaterControl class
        self.twc = TidalWaterControl()

        # Create an instance of the MoonPhaseControl class
        self.mpc = MoonPhaseControl()

        # Create an instance of the IntervalMelody class.
        self.chorale = IntervalMelody()
        
        # Create an instance of the MarkovMelody class
        self.markovMel = MarkovMelody()
        
        # Create an instance of the CloudPlayer class
        self.cloudPlayer = CloudPlayer()

        # Create an instance of the RandPlayer class
        self.rplay = RandPlayer()

        # Create an instance of the XmlWriter class
        self.xw = XmlWriter()

        # flag for csound vst plugins, set to 1 when plugins loaded and ready
        self.csoundVstPluginsReady = 0
        self.csoundVstPluginBanksReady = 0
        
        # initialize input parameters
        self.moonPhase = 0.25
        self.moonIlluminated = 0.5
        self.temperature = 0.5
        self.temperatureCelsius = 25
        self.temperatureAverage = 0.5
        tFile = open('temperatureList.txt', 'r+') # read yesterday's temperatures from file. Must be from file in case application is restarted.
        tList = tFile.readlines()
        tList = eval(tList[0])
        self.temperatureList = tList # a list of length 24, used for saving temperatures by the hour
        tFile.close()
        self.audienceSensor = 1
        self.audienceSensorActivated = 1
        self.lightIntensity = 0.5
        self.lightAverage = 0.5
        self.lightList = [0,0,0,0,0]
        self.waterLevel = 0.25
        self.waterSpeed = 0.5
        self.waterDirection = 1
        self.year = 0
        self.month = 0
        self.day = 0
        self.hour = 0
        self.minute = 0
        self.second = 0
        self.weekday = 0
        self.yearday = 0

        self.doUpdateGui = 1    # let automatic parameter updates do an update of the gui
        self.automaticParameterUpdate = 1 # switch between GUI or automatic update of input parameters
        self.applicationIdleState = 'active' # switch application from idle state (low volume) to active (normal volume). When 0, normal volume is set.
        self.masterAudioLevel = 1.0
        
        # class variables related to sonic variation
        self.formantStep = 2
        self.melodicInstruments = ['Sviolin', 'Ssynth', 'fofVoice', 'fofZyne', 'Vib', 'Marimba', 'SinFM', 'Mflute', 'Mboys'] # update this when more instruments available 
        
        # interval series related to date and time
        # Time of day, interval lists, and index list for retreival of these
        self.intervalNight = [-1, +3, -5]
        self.intervalMorning = [+4, +1, -4]
        self.intervalDay = [+9, -5, +8]
        self.intervalEvening = [-2, -4, -1]
        self.intervalTimeOfDay = [self.intervalNight,
                                  self.intervalMorning,
                                  self.intervalDay,
                                  self.intervalEvening]
        # Weekday, interval lists, and index list for retreival of these
        self.intervalMon = [ +5, -7]
        self.intervalTue = [ +1, -5]
        self.intervalWed = [ -2, -1]
        self.intervalThu = [ -2, +6]
        self.intervalFri = [ +8, -11]
        self.intervalSat = [ +2, +8]
        self.intervalSun = [ -4, +2]
        self.intervalWeekday = [self.intervalMon,
                                self.intervalTue,
                                self.intervalWed,
                                self.intervalThu,
                                self.intervalFri,
                                self.intervalSat,
                                self.intervalSun]
        # Month, interval lists, and index list for retreival of these
        self.intervalJan = [ +2, +2, +1]
        self.intervalFeb = [ +2, -3, +7]
        self.intervalMar = [ -3, +6, +3]
        self.intervalApr = [ +4, +5, +4]
        self.intervalMay = [ +7, +5, -4]
        self.intervalJun = [ +6, +1, +3]
        self.intervalJul = [ +7, +4, +7]
        self.intervalAug = [ +8, -4, +7]
        self.intervalSep = [ -9, +5, +10]
        self.intervalOct = [ +10, -12, +3]
        self.intervalNov = [ -11, +3, +13]
        self.intervalDec = [ +12, -7, -16]
        self.intervalMonth = [self.intervalJan,
                              self.intervalFeb,
                              self.intervalMar,
                              self.intervalApr,
                              self.intervalMay,
                              self.intervalJun,
                              self.intervalJul,
                              self.intervalAug,
                              self.intervalSep,
                              self.intervalOct,
                              self.intervalNov,
                              self.intervalDec]


    ## Creates a voicegroup. This is called from a controller, ex gui.
    #
    #  @param self The object pointer.
    #  @param startstop Binary variable where 0=start voicegroup, 1=stop voicegroup.
    #  @param voiceGroup Voicegroup to be started or stopped.
    #  @param voiceGroupControl Voicegroup to adjust controls for.
    #  @param voiceGroupLevel The output level for this voicegroup
    #  @param voiceGroupReverb The reverb send for this voice group
    #
    def makeVoiceGroup(self, startstop, voiceGroup, voiceGroupLevel = 0.5, voiceGroupReverb = 0.2):
        '''
        Start or stop a voice group
        '''
        if startstop == 1:
            pfields = (501, 0, 2, voiceGroup) # start the voice group instrument

        if startstop == 0:
            pfields = (501, 0, 2, -voiceGroup)
            
        self.csMessages.csoundEventGeneric(pfields)
        
        # Seems to be required for some obscure reason
        print "voice group initialize", startstop, "for voice group", voiceGroup
        time.sleep(0.1)

        if startstop == 1:
            self.csMessages.sendControlToCsound("Level", voiceGroupLevel, voiceGroup)
            self.csMessages.sendControlToCsound("ReverbSend", voiceGroupReverb, voiceGroup)


    ## Plays a markov melody.
    #
    #  @param self The object pointer.
    #  @param voice Which Markov voice to play.
    #  @param seed <explanation of seed parameter>.
    #  @param paramType <explanation of paramType parameter>.
    #  @param prevPitch <explanation of prevPitch parameter>.
    #  @param prevIndex <explanation of prevIndex parameter>.
    #
    def playMarkovMel(self, voice, seed, paramType='pitch', prevPitch=60, prevIndex='None'):
        
        try:
            pfields, delta, nextSeed, pitch, index = self.markovMel.playMarkovMel(voice, seed, paramType, prevPitch, prevIndex, self.theTime.bpm)
        except:
            print 'eventCaller.playMarkovMel: could not find event'
            return
                
        self.theTime.insertQueueWithOffset(delta-0.01, ['markovMelPitchNotInUse', voice])
        
        self.csMessages.csoundEventGeneric(pfields)
        
        # send delta time to timedEvents, restart process
        if self.markovMel.getAutoNextEventMarkov(voice) == 1:
            self.startTimedMarkov(delta, voice, nextSeed, paramType, pitch, index)        


    ## Start a timed events process, generating events data from markov chain.
    #
    #  @param self The object pointer.
    #  @param delta <explanation of delta parameter>.
    #  @param voice <explanation of voice parameter>.
    #  @param seed <explanation of seed parameter>.
    #  @param paramType <explanation of paramType parameter>.
    #  @param prevPitch <explanation of prevPitch parameter>.
    #  @param prevIndex <explanation of prevIndex parameter>.
    #
    def startTimedMarkov(self, delta, voice, seed=[None], paramType='pitch', prevPitch=60, prevIndex='None'):
        # print 'timed markov voice', voice
 
        self.markovMel.setAutoNextEventMarkov(1, voice)

        if delta >= 0:
            self.theTime.insertQueueWithOffset(delta, ['markovMel', voice, seed, paramType, prevPitch, prevIndex])


    ## Starts a timed process generating a harmony melody to markov melody voice 1.
    #
    #  @param self The object pointer.
    #  @param delta <explanation of delta parameter>.
    #  @param voice <explanation of voice parameter>.
    #  @param seed <explanation of seed parameter>.
    #  @param paramType <explanation of paramType parameter>.
    #  @param prevPitch <explanation of prevPitch parameter>.
    #  @param prevIndex <explanation of prevIndex parameter>.
    #
    def startTimedMarkov2(self, delta, voice, seed=[None], paramType='pitch', prevPitch=60, prevIndex='None'):
        # find a markovMel event in self.theTime.queue,
        # insert a voice 2 event at the same time stamp as the next markovMel event

        self.markovMel.setAutoNextEventMarkov(1, voice)

        for event in self.theTime.queue:
            if event[1][0] == 'markovMel':
                timeStamp = event[0]
                self.theTime.insertQueue(timeStamp, ['markovMel', voice, seed, paramType, prevPitch, prevIndex])
                return
        print "no events for markov melody voice 1, secondary voice event not inserted in queue"
        if len(self.theTime.queue) == 0:
            print 'time queue has no events'


    ## Stops the markov event generating process.
    #
    #  @param self The object pointer.
    #  @param voice Which Markov voice to stop (default=all)
    #
    def stopMarkov(self, voice='all'):
        if (voice=='all'):
            for i in range(0,3):
                self.markovMel.setAutoNextEventMarkov(0, i)
        else:        
            self.markovMel.setAutoNextEventMarkov(0, voice)

        
    ## Start or stop the tidal noise sound layer procedure.
    #
    #  @param self The object pointer.
    #  @param value Boolean variable where 1=start and 0=stop the tidal noise sound layer procedure.
    #
    def tidalNoise(self, value):
        voiceGroup = 9
        if value == 1:
            beadwaveEventPending = 0
            for event in self.theTimeSeconds.queue:
                if 'tidalPhiSem' in event[1]:
                    beadwaveEventPending = 1
                    #print '*** debug: beadwave command aborted, there is already one pending beadwave (tidalPhiSem) event in the timed queue'
                    #print 'queue: ', self.theTimeSeconds.queue
            # if there is no pending events in the timed queue (do not allow several simultaneous beadwave events)
            if beadwaveEventPending == 0:
                pfieldsNoise = (1100, 0, -1) # start the tidal noise instrument
                pfieldsFilter = (1110, 0, -1, voiceGroup) # start the tidal sweep filter instrument
                self.autoPhiSemTrig = 1
                self.tidalPhiSem() # start the timed process generating phiSem events
                self.csMessages.csoundEventGeneric(pfieldsNoise)
                self.csMessages.csoundEventGeneric(pfieldsFilter)
        if value == 0:
            pfieldsNoise = (-1100, 0, 1)
            pfieldsFilter = (-1110, 0, 1, voiceGroup)
            self.autoPhiSemTrig = 0
            self.csMessages.csoundEventGeneric(pfieldsNoise)
            self.csMessages.csoundEventGeneric(pfieldsFilter)

    
    ## Start a timed process, generating events for the cutsamples player
    #
    #  @param self The object pointer.
    # 
    def startRandplayer(self):
        # allow only one instance of this player, do not allow starting if it is already running
        rPlayEventPending = 0
        for event in self.theTime.queue:
            if 'randPlayer' in event[1]:
                rPlayEventPending = 1
                #print '*** debug: randPlayer command aborted, there is already one pending randPlay event in the timed queue'
                #print 'queue: ', self.theTime.queue
        if rPlayEventPending != 1:
            voiceGroup = 11
            sampleName, delta, velocity, pan = self.rplay.getRplayData()
            #print 'randPlay', sampleName
            self.csMessages.csoundOneshotSample(voiceGroup, sampleName, velocity, pan)
            delta *= 60/self.theTime.bpm 
            if self.rplay.autoContinueFlag == 1:
                self.theTime.insertQueueWithOffset(delta, ['randPlay'])

    
    ## Sets the autocontinue flag for the randPlayer
    # 
    #  @param self The object pointer
    #  @parame value The value of the flag 
    #
    def setRandPlayerContinueFlag(self, value):
        self.rplay.autoContinueFlag = value

    ## Sets parameters for the RandPlayer composition module
    #
    #  @param self The object pointer.
    #  @param paramName The name of the parameter type to be set
    #  @param value The value to set it to
    #
    def setRandPlayParameter(self, paramName, value):
        if paramName == 'rhythmIntensity':
            self.rplay.rhythmIntensity = value

    ## Start a timed process, generating PhiSem percussion ticks.
    #
    #  @param self The object pointer.
    #
    def tidalPhiSem(self):
        # an additional data argument could be used to allow timeQueue to store parameters for an event,
        parameters = self.tws.tidalPhiSemParameters()
        delta = parameters.pop(0)
        self.csMessages.csoundBeadWave(delta, parameters)
        if self.autoPhiSemTrig == 1:
            self.theTimeSeconds.insertQueueWithOffset(delta, ['tidalPhiSem', 0])

    
    ## Generate a melody note using the ruleChorale (intervalMelody) composition module. 
    #  Insert a "next event" for the same melody into the timed queue.
    #  The rhythm and melody is based on a simple interval series melody generator, in module "intervalMelody.py"
    #
    #  @param self The object pointer.
    #  @param voice The voice number for this melody
    #  @param basePitch The base pitch used for calculating the next pitch (base pitch + interval)
    #  @param mutationType The mutation of the interval series currently in use
    #  @param seriesIndex The current index into the interval series
    #  @param remainingRhythm The remaining list of time values, used one by one, refilled in intervalMelody module when empty
    #  @param formant A sonic modulation parameter changing on an event by event basis. 
    #
    def choraleEvent(self, voice, basePitch, mutationType='normalMutation', seriesIndex=-1, remainingRhythm=[], formant=2):
        # check for double trigs, more than one running instance of a ruleChorale voice
        # find out if there's pending events for this ruleChorale voice in the timed queue
        currentlyPendingVoice = 0
        for event in self.theTime.queue:
            if ['simpleChorale', voice] == event[1][:2]:
                currentlyPendingVoice = 1
                # print '*** debug: chorale event skipped, pending events for same voice in timed queue. Event in queue is:', event

        if currentlyPendingVoice == 0:
            pitch, mutationType, seriesIndex, delta, duration, velocity, phraseEndFlag, remainingRhythm = self.chorale.nextNote(voice, basePitch, mutationType, seriesIndex, remainingRhythm)
            instr = self.ruleChoraleInstrument[voice] # find the instrument to be used for this voice
            #instr = 1006
            duration = duration * (60.0/self.theTime.bpm) * 1.2#* (60.0/self.theTime.bpm) # hack, to get even longer duration at lower tempos
            delta = delta * (60.0/self.theTime.bpm)
            #print 'chorale event', voice, delta, duration
            #print 'chorale delta and duration', delta, duration
            voiceGroup = 1 + voice # voiceGroups 1,2,3,4,5
    
            # random formant (modulation) generator (float in range 0-4)
            formant += (random.random()*self.formantStep)
            if formant > 4:
                self.formantStep *= -1 # turn around
                over = formant - 4
                formant = 4 - over
            if formant < 0:
                self.formantStep *= -1 # turn around
                under = abs(formant)
                formant = under
                
            self.csMessages.sendControlToCsound("FofVoiceFormant1", formant)
            self.csMessages.sendControlToCsound("StringSynthCutoff", (formant*0.075)+0.54)
            
            # send note event
            expression1 = (formant/4.0) * (self.formantStep*0.25) # conversion from formant type to expression type modulation
                                                                  # the expression modulation value should be lower with lower formantStep values
            panList = [0.16, 0.66, 0.5, 0.33, 0.84] # pan pr voice in 5-voice polyphony
            pan = panList[voice] + (random.random()*0.05)
            self.csMessages.csoundEvent(instr, duration, voiceGroup, pitch, velocity, expression1, pan)
    
            # schedule the updating of chorale1.pitchClassesInUse when the note is turned off
            self.theTime.insertQueueWithOffset(delta-0.01, ['simpleChoralePitchNotInUse', voice])
    
            if self.autoChorale[voice] == 1:
                self.theTime.insertQueueWithOffset(delta, ['simpleChorale', voice, pitch, mutationType, seriesIndex, remainingRhythm, formant])
    
    
    ## Starts a timed process generating a ruleChorale melody. 
    #  If any ruleChorale voice is already active, wait until the next event in the active melody before starting this melody
    #  The rhythm and melody is based on a simple interval series melody generator, in module "intervalMelody.py"
    #
    #  @param self The object pointer.
    #  @param voice The voice number for this melody
    #  @param basePitch The base pitch used for calculating the next pitch (base pitch + interval)
    #  @param mutationType The mutation of the interval series currently in use
    #  @param seriesIndex The current index into the interval series
    #  @param remainingRhythm The remaining list of time values, used one by one, refilled in intervalMelody module when empty
    #  @param formant A sonic modulation parameter changing on an event by event basis. 
    #
    def startChorale(self, voice, basePitch, mutationType='normalMutation', seriesIndex=-1, remainingRhythm=[], formant=2):
        # find other voice events in self.theTime.queue,
        # insert a secondary voice event at the same time stamp as the next voice event
        #print 'starting chorale voice %i' %voice
        done = 0
        self.autoChorale[voice]=1
        for event in self.theTime.queue:
            #print 'startChorale' ,event
            if done == 0:
                if event[1][0] == 'simpleChorale':
                    timeStamp = event[0]
                    self.theTime.insertQueue(timeStamp, ['simpleChorale', voice, basePitch, mutationType, seriesIndex, remainingRhythm, formant])
                    #print 'chorale event in voice %i inserted at time:' %voice, timeStamp
                    done = 1 # insert only one event, in case more then one is already in the list
        if done == 0: # if no events was found in the timed queue, start the voice at once
            self.theTime.insertQueueWithOffset(0, ['simpleChorale', voice, basePitch, mutationType, seriesIndex, remainingRhythm, formant])

    ## Stops the interval melody generating process (chorale).
    #
    #  @param self The object pointer.
    #  @param voice Which chorale to stop (default=all)
    #
    def stopChorale(self, voice='all'):
        if (voice=='all'):
            for i in range(0,5):
                self.autoChorale[i] = 0
        else:        
            self.autoChorale[voice] = 0



    ## Set the instrument used for each of the voices in the ruleChorale
    #
    #  @param self The object pointer.
    #  @param voice The ruleChorale voice to set the instrument for
    #  @instrumentString A string representing the name of the instrument to be used for this voice
    #
    def setChoraleVoiceInstrument(self, voice, instrumentString):
        self.ruleChoraleInstrument[voice] = self.instrumentDict[instrumentString]
        # instrument 1007 is fofVoice, this is monophonic and has identical copies at 1008, 1009, 1010 and 1011
        # if this instrument is to be used, add voice number (0-4) to the instrument number
        if (self.ruleChoraleInstrument[voice] == 1007):
            self.ruleChoraleInstrument[voice] += voice
        try:
            self.ruleChoraleInstrumentsInVoices[voice] = instrumentString # update a list of instruments currently in use, for instrumentation algorithms
        except:
            self.ruleChoraleInstrumentsInVoices.append(instrumentString) # instrument selection from gui can add mor voices than currently active, this is a hack to allow this kind of gui control
            print 'instrument assignment hack, the instrument selection might not be in the correct voice'

    ## Activate volume change for partikkelCloud. The volume change is interpolated over a period of 1 second for 'on', 6 seconds for 'off'
    #
    #  @param self The object pointer    
    #  @param onoff The argument setting the volume to 1 or 0
    #
    def cloudVolume(self, onoff):
        if onoff == 'on':
            start = 0
            end = 1
            duration = 1
        else:
            start = 1
            end = 0
            duration = 6
        self.csMessages.csoundEventGeneric([1200, 0, duration, start, end])


           
    ## Playback of the currently loaded particle cloud automation in cloudPlayer
    #
    #  @param self The object pointer    
    def playCloud(self, segment='first'):
        for p in self.cloudPlayer.parameterTypes:
            # play the cloud parameter automation
            self.cloudSegment(p, segment)
            rDevParameter = p + 'Rdev'
            self.cloudSegment(rDevParameter, segment)


    ## Starts a timed process generating one segment of cloud automation at a time.
    # 
    #  @param self The object pointer
    #  @param parameter A valid parameter "prefix", e.g. TimeposRdev. A suffix, e.g. Start, will be appended to format the full parameter string.
    #  @param segment Sets the segment type to "first" or "second" (each cloud preset has a breakpoint style automation consisting of 2 segments)
    # 
    def cloudSegment(self, parameter, segment):
        instr = 1201
        parameterNum, start, duration, curve, end, maptype = self.cloudPlayer.getCloudSegmentValues(parameter, segment)
        self.csMessages.csoundCloudSegment(parameterNum, start, duration, curve, end, maptype)
        delta = duration
        if segment == 'first':
            # schedule another event in the timed queue
            self.theTime.insertQueueWithOffset(delta, ['cloudSegment', delta, parameter, 'second'])
        
    ## Starts a timed process playing back a sequence of particle cloud automation presets
    # 
    #  @param self The object pointer
    # 
    def cloudSequencePlay(self):
        sequencerEventPending = 0
        for event in self.theTimeSeconds.queue:
            if 'cloudSequence' in event[1]:
                sequencerEventPending = 1
                #print '*** debug: cloudSequencePlay command aborted, there is already one pending cloudSequence event in the timed queue'
                #print 'queue: ', self.theTimeSeconds.queue
        # if the auto continue flag is set, AND there is no pending events in the timed queue (do not allow several simultaneous sequence players)
        if (self.cloudPlayer.cloudSequenceContinueFlag == 1) and (sequencerEventPending == 0):
            try:
                cloudData = self.cloudSequenceList.pop(0)
                #print '***debug cloudSequence:', cloudData, 'at time:', time.localtime()
                #print 'cloud sequence after pop', self.cloudSequenceList
                try:
                    cloudPreset, duration = cloudData.split(', ') # it's a string, so needs to be unpacked this way
                    duration = float(duration)
                    self.cloudPlayer.cloudDuration = duration
                    if cloudPreset == 'interpolate':
                        self.cloudValuesInterpolateFromCurrentToNextPresetStart() # load the interpolate preset
                        self.playCloud(segment='second') # interpolate preset only uses the second segment
                    elif cloudPreset == 'static':
                        self.cloudValuesStaticPreset() # load the static preset
                        self.playCloud(segment='second') # static preset only uses the second segment
                    else:
                        self.loadCloudPreset(cloudPreset)
                        self.playCloud()
                    # schedule another event in the timed queue
                    self.theTimeSeconds.insertQueueWithOffset(duration, ['cloudSequence'])
                    # update gui
                    if self.doUpdateGui == 1:
                        self.gui.setCloudSequenceList(self.cloudSequenceList)
                except:
                    print 'eventCaller.cloudSequencePlay: check format of item "%s" in cloud sequence list' %cloudData
                    print 'skipping to next cloud sequence event'
                    self.cloudSequencePlay()
            except:
                # insert a new cloudSequencePlay event in the timed queue, waiting a few seconds for cloudData
                #print 'no items in cloudSequenceList at time:', time.localtime()
                waitTime = 5
                self.theTimeSeconds.insertQueueWithOffset(waitTime, ['cloudSequence'])
                cloudData = None

    ## Save a sequence (list) of particle cloud automation presets
    # 
    #  @param self The object pointer
    # 
    def cloudSequenceSave(self):
        cloudData = copy.copy(self.cloudSequenceList)
        filenamePre = self.gui.cloudSequenceNameCtrl.GetLineText(0)
        f = file('presets/'+filenamePre+'.csq', 'w')
        for line in cloudData:
            f.write(line+'\n')
        f.close()

    ## Recall a sequence (list) of particle cloud automation presets
    # 
    #  @param self The object pointer
    # 
    def cloudSequenceRecall(self):
        filenamePre = self.gui.cloudSequenceNameCtrl.GetLineText(0)
        f = file('presets/'+filenamePre+'.csq', 'r')
        cloudData = []
        for line in f.readlines():
            line = line.splitlines(0) # get rid of newline character            
            cloudData.append(line[0]) # use indexing [0] because the type was changed to list during splitlines
        self.cloudSequenceList = cloudData
        # update gui
        if self.doUpdateGui == 1:
            self.gui.setCloudSequenceList(cloudData)
        f.close()

    ## Sets the autocontinue flag for the process playing back a sequence of particle cloud automation presets
    # 
    #  @param self The object pointer
    #  @parame value The value of the flag 
    #
    def setCloudSequenceContinueFlag(self, value):
        self.cloudPlayer.cloudSequenceContinueFlag = value

    ## Loads a preset for cloud automation (a Cloud) into the cloudPlayer.
    #  The presets are read from file in cloudPlayer upon application start, 
    #  the loading process just make the current preset of cloudPlayer point to the presetName
    #
    # @param self The object pointer
    # @param presetName The name of the cloud specification to be loaded
    #
    def loadCloudPreset(self, presetName):
        self.cloudPlayer.makePresetCurrent(presetName)

    ## Interpolate from the current value to the start value of the next preset to be called in a cloud sequence.
    #
    #  Get the current values for all automation channels used in the particle cloud player.
    #  Store the values as 'Middle' values of the current cloud preset.
    #  Get the starting values for the next preset in the cloud sequence list.
    #  Store these values as 'End'  values of the current cloud preset.
    #  The interpolation can be executed by calling self.cloudPlaySegment('second')
    #
    # @param self The object pointer
    #
    def cloudValuesInterpolateFromCurrentToNextPresetStart(self):
        # find the name of the next preset and check if it's valid
        alist = copy.copy(self.cloudSequenceList)
        # the following should be moved to cloudPlayer ###
        #print 'current cloud preset: interpolate'
        try:
            nextPreset = alist.pop(0) # find the first in the list
            nextPresetName, dur = nextPreset.split(', ') # it's a string, so has to be unpacked this way
            self.cloudPlayer.loadedPresets.index(nextPresetName) # if it's' a valid preset name, this operation will not result in an error
        except:
            print 'eventCaller.cloudValuesInterpolateFromCurrentToNextPresetStart: no next preset in cloud sequence list, or preset name not found'
            print 'interpolation automation failed'
            return
        # get end values for current preset and start values of the next preset, update cloud parameter values accordingly
        for p in self.cloudPlayer.parameterTypes:
            self.setCloudParameterValue(p+'Middle', self.cloudPlayer.parameters[p+'End'])
            self.setCloudParameterValue(p+'Time2', 1.0)
            self.setCloudParameterValue(p+'Curve2', 0.0)
            self.setCloudParameterValue(p+'End', eval('self.cloudPlayer.presetDict_'+nextPresetName+'["'+p+'Start"]'))
            self.setCloudParameterValue(p+'RdevMiddle',self.cloudPlayer.parameters[p+'RdevEnd'])
            self.setCloudParameterValue(p+'RdevTime2', 1.0)
            self.setCloudParameterValue(p+'RdevCurve2', 0.0)
            self.setCloudParameterValue(p+'RdevEnd', eval('self.cloudPlayer.presetDict_'+nextPresetName+'["'+p+'RdevStart"]'))

    ## A static cloud preset, using the current values as both start and end. Used as a "hold" or "wait" type cloud in a sequence.
    #
    #  Get the current values for all automation channels used in the particle cloud player.
    #  Store the values as 'Middle' and 'End' values of the current cloud preset.
    #  The static preset is executed by calling self.cloudPlaySegment('second')
    #
    # @param self The object pointer
    #
    def cloudValuesStaticPreset(self):
        # the following should be moved to cloudPlayer ###
        #print 'current cloud preset: static'
        # get current values of the chn channels and start values of the next preset, update cloud parameter values accordingly
        for p in self.cloudPlayer.parameterTypes:
            self.setCloudParameterValue(p+'Middle', self.cloudPlayer.parameters[p+'End'])
            self.setCloudParameterValue(p+'Time2', 1.0)
            self.setCloudParameterValue(p+'Curve2', 0.0)
            self.setCloudParameterValue(p+'RdevMiddle',self.cloudPlayer.parameters[p+'RdevEnd'])
            self.setCloudParameterValue(p+'RdevTime2', 1.0)
            self.setCloudParameterValue(p+'RdevCurve2', 0.0)


    ## Update the menu object in the Gui to reflect the presets in memory
    #
    #  @param self The object pointer
    #
    def updateGuiWithCloudPresetNames(self):
        self.gui.updateCloudPresetComboBox(self.cloudPlayer.loadedPresets)
   
    ## Select the waveform(s) used for particle clouds
    #
    #  @param self The object pointer
    #  @param waveNum The wave number (1,2,3,4) to be set
    #  @param waveName The name of the waveform to be selected
    #
    def cloudWaveSelect(self, waveNum, waveName):
        chnName = "particleWave"+str(waveNum)
        self.csMessages.sendControlToCsound(chnName, self.csMessages.getChnValue(waveName))
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateCloudWave(waveNum, waveName)

    ## Get a list of the sound files in the "samples/particleWaves" directory
    #
    #  @param self The object pointer
    #
    def getCloudWavefileNames(self):
        files = os.listdir('samples/cloudWav')
        # check that they are valid wave file names
        for f in files:
            if f.find('.wav') == -1:
                files.remove(f) 
        return files

    ## Sets the Cloud duration for the cloud player
    #
    #  @param self The object pointer.
    #  @param duration the cloud duration
    #
    def setCloudDuration(self, duration):
        self.cloudPlayer.cloudDuration = duration

    ## Sets individual parameter values in the cloudPlayer current preset
    #
    #  @param self The object pointer
    #  @param parameterName The parameter of the cloud automation
    #  @parame value The value to set the parameter to
    #
    def setCloudParameterValue(self, parameterName, value):
        self.cloudPlayer.parameters[parameterName] = value

    ## Wrapper function for listCsoundBusChannels.
    #
    #  @param self The object pointer.
    #
    def listCsoundBusChannels(self):
        self.csMessages.listCsoundBusChannels()
        
    
    ## Wrapper function for sending controls to Csound from GUI or other interfaces.
    #
    #  @param self The object pointer.
    #  @param name What parameter to adjust; ReverbSend, Level or pitchBend.
    #  @param value The new value of the parameter.
    #  @param voiceGroup The voice group to modify (default = None).
    #
    def sendControlToCsound(self, name, value, voiceGroup = None):
        self.csMessages.sendControlToCsound(name, value, voiceGroup)
    
    
    ## Sets the Markov rangelist.
    #
    #  @param self The object pointer.
    #  @param rangeList the Markov range list.
    #
    def setRangeList(self, rangeList):
        self.markovMel.voiceRange = rangeList

    
    ## Sets the "Markov-out-of-range" score.
    #
    #  @param self The object pointer.
    #  @param value the "Markov-out-of-range" score.
    #
    def setMarkovOutOfRangeScore(self, value):
        # set score for out of range pitches in Markov melody (usually negative)
        self.markovMel.outOfRangeScore = value
    
    
    ## Sets the Markov event significance score.
    #
    #  @param self The object pointer.
    #  @param value the Markov event significance score.
    #
    def setMarkovEventSignificanceScore(self, value):
        # set score for event significance in markov melody
        self.markovMel.eventSignificanceScore = value

    
    ## Sets the Markov index follow score.
    #
    #  @param self The object pointer.
    #  @param value the Markov index follow score.
    #
    def setMarkovIndexFollowScore(self, value):
        # set score for index following (original order) in markov melody
        self.markovMel.indexFollowScore = value

    
    ## Sets the Markov harmonic score.
    #
    #  @param self The object pointer.
    #  @param value the Markov harmonic score.
    #
    def setMarkovHarmonicScore(self, value):
        # set (master weight) score for harmonic relationships between simultaneous voices
        self.markovMel.harmonicScore = value

    
    ## Sets the Markov order.
    #
    #  @param self The object pointer.
    #  @param value the Markov order.
    #
    def setMarkovOrder(self, value):
        self.markovMel.markovOrder = value
        print "markov order set to %i" %value
        

    ## Gets the melodic interval series from the ruleChorale melody generator.
    #
    # @param self The object pointer.
    # @return The melodic interval series from the ruleChorale melody generator.
    #
    def getChoraleIntervalSeries(self):
        return self.chorale.getIntervalSeries()
    
    
    ## Update the melodic interval series for the ruleChorale melody generator
    #
    #  @param self The object pointer.
    #  @param intervallist Interval list from user
    #
    def setChoraleIntervalSeries(self, intervallist):
        self.chorale.setIntervalSeries(intervallist)

    ## Update the rhythmic intensity value for the ruleChorale melody generator
    #
    #  @param self The object pointer.
    #  @param intensity The rhytmic intensity
    #
    def setChoraleRhythmIntensity(self, intensity):
        self.chorale.rhythmIntensity = intensity
    
    ## Set the voice range for the rule chorale melody generator
    #
    #  @param voiceRangeList Voice range list from user
    #
    def setChoraleVoiceRange(self, voiceRangeList):
        self.chorale.setVoiceRange(voiceRangeList)
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateRuleChoraleVoiceRangeTextbox(voiceRangeList)

    ## Set the scores for each (of the 11) harmonic intervals.
    #
    #  Input is a list of scores, outputs a list of lists [[interval, score], [i,s]...]
    #
    #  @param scoreList Score list from user
    #
    def setChoraleHarmonicIntervalSet(self, scoreList):
        self.chorale.setHarmonicIntervalSet(scoreList)


    ## Set the harmonic score for the rule chorale melody generator, tilting the bias towards regarding harmony more importent than melody (intervals).
    #
    # @param self The object pointer.
    # @param weight <description of weight>
    #    
    def setChoraleHarmonicScoreWeight(self, weight):
        self.chorale.setHarmonicScoreWeight(weight)


    ## Set the scores for the normal, reversed, inverted and reverseinverted series mutations in the rule chorale melody generator.
    #  The input is a list, outputs to 4 separate variables in ruleChorale.
    #
    # @param self The object pointer.
    # @param mutationScoreList This input is a list, outputs to 4 separate variables in ruleChorale.
    #        
    def setChoraleMutationTypeScores(self, mutationScoreList):
        self.chorale.setMutationTypeScore(mutationScoreList)
        

    ## Sets the score (normally negative) for changing mutation type in ruleChorale.
    # 
    # @param self The object pointer.
    # @param mutationType <description of mutationType>
    #
    def choraleChangeMutationType(self, mutationType):
        self.chorale.changeMutationType(mutationType)
        
    
    ## Enable/Disable midi recording of interval series, clearing any previous interval series when recording new intervals.
    #
    # @param self The object pointer.
    # @param enabled Whether midi recording of interval series should be enabled (1) or disabled (0)
    # @param previousNoteNum The previous note number.
    #
    def setChoraleIntervalSeriesRecordEnable(self, enabled, previousNoteNum):
        self.midiControl.setChoraleIntervalSeriesRecordEnable(enabled, previousNoteNum)


    ## Updates the GUI with given interval series
    #
    # @param self The object pointer.
    # @param intervalSeriesString A string of the interval series
    #
    def updateRuleChoraleIntervalSeriesGUI(self, intervalSeriesString):
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateRuleChoraleIntervalSeriesTextbox(intervalSeriesString)
        
    ## Sends a direct Csound event string to cs-messages.
    #
    #  @param self The object pointer.
    #  @param csEvent the Csound event string.
    #
    def setCsoundEvent(self, csEvent):
        self.csMessages.setCsoundEvent(csEvent)
        
    
    ## Sends a song name to markovMel.
    #
    #  @param self The object pointer.
    #  @param name the song name.
    #
    def importSong(self, name):
        self.markovMel.importSong(name)

    
    ## Passes new value of event significance in song to markovMel.
    #
    #  @param self The object pointer.
    #  @param songName The name of the song to be rewritten event significance to.
    #  @param value the new event significance in song.
    #
    def rewriteEventSignificanceInSong(self, songName, value):
        self.markovMel.rewriteEventSignificanceInSong(songName, value)


    ## Sets the Markov harmonic interval score.
    #
    #  @param self The object pointer.
    #  @param scorelist an array of new Markov harmonic interval scores.
    #
    def setHarmonicIntervalScore(self, scorelist):
        if len(scorelist) < 11:
            print 'warning: you did specify score for only %i out of 11 intervals' %len(scorelist)
        index = 0
        for item in scorelist:
            self.markovMel.harmonicIntervalScore[index] = [index,item]
            index += 1
        print 'current harmonicIntervalScore : ', self.markovMel.harmonicIntervalScore

    ## Update a comparision value for the current temperature
    #
    #  @param self The object pointer.
    # 
    def updateTemperatureAverage(self):
        '''
        The current temperature is stored once every hour. 
        The comparision value is an average of yesterday's temperatures at the same hour, and at hours +1 and -1.
        '''
        if self.minute <= 2: # allow this to be done at minute 0,1,and 2 (several attempts in case clock is off, I'm feeling nervous today...))
            average = (self.temperatureList[self.hour]+self.temperatureList[(self.hour-1)%24]+self.temperatureList[(self.hour+1)%24]) / 3.0
            self.inputParameterMappings('temperatureAverage', average)
        if 3 <= self.minute < 5: # allow this to be done at minute 3,4,5
            self.temperatureList[self.hour] = self.temperature
            tFile = open('temperatureList.txt', 'w+')
            tFile.write(str(self.temperatureList))
            tFile.close()

    ## Get an average of the light intensity over the last 5 minutes
    #
    #  @param self The object pointer.
    # 
    def updateLightAverage(self):
        '''
        Save the lightIntensity into a list, pop oldest value from list, get average of values in list
        '''
        self.lightList.append(self.lightIntensity)
        if len(self.lightList) > 5:
            self.lightList.pop(0)
        average = 0
        for item in self.lightList:
            average += item
        #print 'lightAverage', average / len(self.lightList)
        self.inputParameterMappings('lightAverage', average / len(self.lightList))


    ## Update the XML file contining sensor (input parameters) data
    #  
    #  @param self The object pointer.
    #
    def writeXmlFile(self, filename = 'sensorData.xml'):
        self.xw.moonPhase = self.moonPhase
        self.xw.moonIlluminated = self.moonIlluminated
        self.xw.temperature = self.temperatureCelsius  
        self.xw.temperatureAverage = self.temperatureAverage  
        self.xw.lightIntensity = self.lightIntensity  
        self.xw.lightAverage = self.lightAverage  
        self.xw.waterLevel = self.waterLevel  
        self.xw.waterSpeed = self.waterSpeed  
        self.xw.waterDirection = self.waterDirection
        self.xw.makeXmlFile(filename)


    ## Get the data for the tidal water. Flow direction, water level, water speed.
    #  
    #  @param self The object pointer.
    #
    def getTidalData(self):
        tData = list(self.twc.getTidalData())
        #print 'eventCaller.getTidalData', tData, 'pos, dir, levl, speed'
        if tData[1] == 'Up': # convert from string ('Up' or 'Down') to int (1 or -1) 
            tData[1] = 1
        else: 
            tData[1] = -1
        return tData

    ## Get the Date and time, one minute precision
    #  
    #  @param self The object pointer.
    #
    def getDateAndTime(self):
        now = list(time.localtime())[:8]
        return now

    ## Initiate calls to functions to be called once every minute
    #  
    #  @param self The object pointer.
    #
    def eachMinute(self):
        self.year, self.month, self.day, self.hour, self.minute, self.second, self.weekday, self.yearday = self.getDateAndTime()
        position, direction, level, speed = self.getTidalData()
        moonphase, moonIlluminated = self.mpc.getPhaseData()
        deltaTime = 60
        self.theTimeSeconds.insertQueueWithOffset(deltaTime, ['eachMinute'])
        #
        # call to light and temperature averaging methods here
        #
        self.updateTemperatureAverage()
        self.updateLightAverage()
        # call inputParameterMappings with updated values for all input parameters
        if self.automaticParameterUpdate == 1:
            self.inputParameterMappings('moonPhase', moonphase)
            self.inputParameterMappings('moonIlluminated', moonIlluminated)
            self.inputParameterMappings('waterLevel', level)
            self.inputParameterMappings('waterDirection', direction)
            self.inputParameterMappings('waterSpeed', speed)
            self.executeInputParameterMappings()
            self.writeXmlFile()
        if self.audioWriteToDiskPending == 0:
            self.scheduleAudioWriteToDisk(21600) # wait at least 21600 seconds before next write (6 hours)
    
    ## Input parameter mapping, for all input parameters to the Flyndre installation (temperature, light, moonphase, tidal water, datetime)
    #  See also the method "eachMinute" for additional input mappings related to date and time
    #  
    #  @param self The object pointer.
    #  @param name The name of the input parameter.
    #  @param value The value of the input parameter.
    #
    def inputParameterMappings(self, name, value):
        if name == 'moonPhase':
            self.moonPhase = value # update class variable for other mappings to use
        if name == 'moonIlluminated':
            self.moonIlluminated = value # 2*(abs(abs(0.5-value)-0.5)) # higher values around full moon (phase = 0.5)            
            print 'moonIlluminated', self.moonIlluminated
            return # do not update GUI for this parameter, it does not have a GUI control
        if name == 'temperature':
            self.temperature = value # update class variable for other mappings to use
        if name == 'temperatureAverage':
            self.temperatureAverage = value # update class variable for other mappings to use
        if name == 'lightIntensity':
            self.lightIntensity = value # update class variable for other mappings to use
        if name == 'lightAverage':
            self.lightAverage = value # update class variable for other mappings to use
        if name == 'waterLevel':
            self.waterLevel = value # update class variable for other mappings to use
            self.setTWSparameter(name, value)
        if name == 'waterSpeed':
            self.waterSpeed = value # update class variable for other mappings to use
            self.setTWSparameter(name, value)            
        if name == 'waterDirection':
            self.waterDirection = value # update class variable for other mappings to use
            self.setTWSparameter(name, value)
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateInputParameters(name, value)

    ## Execute nput parameter mapping, for all input parameters. This is done as a separate method to ensure that all parameters are updated before actually executing the mapping
    #  See also the methods "eachMinute" and self.inputParameterMappings 
    #  
    #  @param self The object pointer.
    #
    def executeInputParameterMappings(self):
        ################################################################################################################
        # Tidal water sound parameters
        '''
        Mapping for tidal Water
            - brightness = 0.5+((light-lightAverage)*0.5) +(timeOfDay*0.3), limit 0-1 range
            - pitchSpread = (moonIlluminated*0.25) + time of year, 
                0.75 on 20/3, 
                0.35 from 20/5 to 15/10
                0.05 from 20/12 to 10/2
            - decay = 0.5+((temperature - temperatureAverage)*0.7), limit to 0-1 range
            - beadSize = (waterSpeed*0.5) + (moonIlluminated*0.5) 
            - density = 0.25 + (waterLevel*0.7)
            - NoiseVariance = (waterSpeed*0.3) + (waterLevel*0.2) + (moonIlluminated*0.3)
            - noiseFreq = 0.5+((temperature - temperatureAverage)*0.3)+((light-lightAverage)*0.3)
        '''
        # Gliss Speed
        twsGlissSpeed = self.tws.getTwsFilterGlissSpeed()
        self.setTWSparameter('glissSpeed', twsGlissSpeed)
        # Brightness
        timeOfDay = abs(15-(self.hour+3))/12 # time of day centered around a peak at 3 in the afternoon
        twsBrightness = 0.5 + ((self.lightIntensity-self.lightAverage)*0.5) + (timeOfDay*0.3)
        if twsBrightness > 1.0 : twsBrightness = 1.0
        if twsBrightness < 0.0 : twsBrightness = 0.0
        self.setTWSparameter('brightness', twsBrightness)
        # Pitch Spread
        timeOfYearList = [[0,0.05], [41,0.05], [79,0.75], [140,0.35], [288,0.35], [354,0.05], [370, 0.05]]
        #   February 10th = yearday 41, value 0.05
        #   March 20th = yearday 79, value 0.75
        #   May 20th = yearday 140, value 0.35
        #   October 15th = yearday 288, value 0.35
        #   December 20th = yearday 354, value 0.05
        timeOfYearValue = interpolate27List(timeOfYearList, self.yearday)
        twsPitchSpread = timeOfYearValue + (self.moonIlluminated*0.25)
        self.setTWSparameter('pitchSpread', twsPitchSpread)
        # Decay
        twsDecay = 0.5+(self.temperature - self.temperatureAverage)*0.7
        if twsDecay > 1.0 : twsDecay = 1.0
        if twsDecay < 0.0 : twsDecay = 0.0
        self.setTWSparameter('decay', twsDecay)
        # Bead Size
        twsBeadSize = (self.waterSpeed*0.5) + (self.moonIlluminated*0.5) 
        self.setTWSparameter('beadSize', twsBeadSize)
        # Density
        twsDensity = 0.25 + (self.waterLevel*0.7)
        self.setTWSparameter('density', twsDensity)
        # Noise Variance
        twsNoiseVariance = (self.waterSpeed*0.3) + (self.waterLevel*0.2) + (self.moonIlluminated*0.3)
        # Noise Freq
        twsNoiseFreq = 0.5 + ((self.temperature - self.temperatureAverage)*0.3) + ((self.lightIntensity-self.lightAverage)*0.3)
        ################################################################################################################
        # randPlayer parameters
        # Delay level
        delayLevel = (self.waterLevel*0.25)+0.05
        self.sendControlToCsound('rPlayDelayLevel', delayLevel)
        # Filter Freq
        filterFreq = self.lightIntensity * 3000
        self.sendControlToCsound('rPlayHipassFreq', filterFreq)
        # Rhythm intensity
        timeOfYearList = [[0,1], [20,1], [50,0.2], [70,0], [260,0], [290,0.2], [310,1], [370,1]]
        timeOfYearValue = interpolate27List(timeOfYearList, self.yearday)
        intensity = (self.moonIlluminated*self.moonIlluminated*0.6) + (timeOfYearValue*0.4)
        self.setRandPlayParameter('rhythmIntensity', intensity)
        # mapping of available sounds
        self.makeRplaySoundSelection()
        ################################################################################################################
        # ruleChorale parameters
        #
        # Rhythm intensity
        intensity = ((self.moonIlluminated*self.moonIlluminated)*0.4)+ (self.lightIntensity*0.4)+ (self.temperature*0.2)
        self.setChoraleRhythmIntensity(intensity)
        self.makeIntervalSeriesFromDateTime(self.year, self.month, self.day, self.hour, self.minute, self.weekday)
        # Voice range
        rangeLo = 30 + int((self.waterLevel*22)+((self.lightIntensity-self.lightAverage)*30)) 
        rangeHi = rangeLo + 10 + int((self.waterSpeed*17)+(self.moonIlluminated*17))
        if rangeHi > 96 : rangeHi = 96 # upper limit
        self.setChoraleVoiceRange([rangeLo, rangeHi])
        # formantStep size
        formantWeekdayList = [0.0, 0.3, 0.5, 0.4, 0.7, 1.0, 0.4]
        self.formantStep = 1 + ((self.moonIlluminated*self.moonIlluminated*2) + 
                            (self.temperature-self.temperatureAverage) +
                            formantWeekdayList[self.weekday])
        # instrumentation and number of voices
        self.makeChoraleInstrumentationAndVoices() # does not include actually starting and stopping voices
        #print 'instruments in voices: ', self.ruleChoraleInstrumentsInVoices
        # special handling of vst instruments, as there might be stuck notes, send all notes off whenever the instrument is not in use
        if 'Sviolin' not in self.ruleChoraleInstrumentsInVoices:
            #print 'solinaViolin all notes off sent'
            self.csMessages.csoundEventGeneric([1049,10,0.1]) # all notes off for solinaViolin
        if 'Ssynth' not in self.ruleChoraleInstrumentsInVoices:
            #print 'sSynth all notes off sent'
            self.csMessages.csoundEventGeneric([1048,10,0.1]) # all notes off for stringSynth
        if 'fofVoice' not in self.ruleChoraleInstrumentsInVoices: 
            #print 'fofVoices turned off. instruments in voices:', self.ruleChoraleInstrumentsInVoices
            self.csMessages.csoundEventGeneric([1029,4,1]) # all notes off for fofVoices
        ################################################################################################################
        # partikkelCloud parameters
        #
        # cloudPreset sequences
        cloudSequence = self.makeListOfCloudPresets()
        #print '****** cloudSequence *****', cloudSequence
        # insert interpolate and static presets and give each preset a duration
        cloudSequenceList = self.makeCloudSequence(cloudSequence)
        # if cloud sequence list is empty, update it with new list
        if self.cloudSequenceList == []:
            self.cloudSequenceList = cloudSequenceList
            # update gui
            if self.doUpdateGui == 1:
                self.gui.setCloudSequenceList(cloudSequenceList)
        # waveform select every 2nd minute (also run once at application init
        if (self.minute%2 == 0) or (self.mappingInitialized == 0):
            filelist = self.getCloudWavefileNames()
            wave1, wave2, wave3, wave4 = self.makeWaveformSelection(filelist)
            #print 'cloudWaves:', wave1, wave2, wave3, wave4
            self.cloudWaveSelect(1, wave1)
            self.cloudWaveSelect(2, wave2)
            self.cloudWaveSelect(3, wave3)
            self.cloudWaveSelect(4, wave4)

        #   
        # transparency
        timeOfDayList = [[0,0.7], [2,0.9], [6,0.9], [8,0.1], [10,0.3], [19,0.3], [20,0.1], [22,0.6], [24,0.7]]
        timeOfDayValue = interpolate27List(timeOfDayList, self.hour)
        transparency = (self.waterLevel*0.4) + (timeOfDayValue*0.6)
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateCloudParameter('transparency', transparency)
        #print 'cloudTransparency = ', transparency
        self.sendControlToCsound('CloudTransparency', transparency)
        # turbulence
        turbulence = ((self.moonIlluminated*self.moonIlluminated*0.6) + (self.waterSpeed*0.3))
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateCloudParameter('turbulence', turbulence)
        self.sendControlToCsound('CloudTurbulence', turbulence)
        #print 'cloudTurbulence = ', turbulence
        # stereo width
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateCloudParameter('width', 0.8)
        self.sendControlToCsound('CloudWidth', 0.8)
        # reverb
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateCloudParameter('reverb', 0.6)
        self.sendControlToCsound('CloudReverbAmt', 0.6)
        # delay
        delayAmount = 0.05 + ((self.temperature-self.temperatureAverage)*0.25) + (self.temperature*0.25)
        #print 'cloudDelayAmt = ', delayAmount
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateCloudParameter('delay', delayAmount)
        self.sendControlToCsound('CloudDelayAmt', delayAmount)        
        ################################################################################################################
        # Master Tempo mapping
        timeOfDayTempoList = [[0,0.1], [2,0], [5,0], [7,0.4], [9,0.65], [12, 1.0], [18,1.0], [19,0.5], [21,0.8], [23,0.3], [24,0.1]]
        timeOfDayTempoValue = interpolate27List(timeOfDayTempoList, self.hour)
        tempo = 23 + (self.waterSpeed*18) + (self.moonIlluminated*18) + (timeOfDayTempoValue*25)
        self.theTime.bpm = tempo
        # update gui
        if self.doUpdateGui == 1:
            self.gui.updateTempoBpmTextbox(tempo)
        ################################################################################################################
        # Master Volume mapping
        timeOfDayList = [[0,0.3], [2,0.2], [6,0.2], [9,1.0], [21, 1.0], [22,0.8], [23,0.5], [24,0.3]]
        level = interpolate27List(timeOfDayList, (self.hour+(self.minute/60.0)))
        if self.applicationIdleState == 'active':
            self.masterAudioLevel = level
            self.sendControlToCsound('MasterLevel', level)        
            # update gui
            if self.doUpdateGui == 1:
                self.gui.updateMasterLevel(level)
        ################################################################################################################
        # Mapping of which modules will be active, and the amplitude balance between them
        # A variation on the pool-rule approach is used to control this process
        if self.updateModulesActiveFlag == 1:
            self.updateModuleScore()
            self.updateModulesActive()
            self.updateModulesActiveFlag = 0
        if (self.minute % 4) == 0 : 
            self.updateModulesActiveFlag = 1 # change modules active every 4 minutes
        # set flag for init time mapping done
        self.mappingInitialized = 1
    

    ## Generate an interval series for the ruleChorale module with intervals related to current date and time
    #  
    #  @param self The object pointer.
    #
    def makeIntervalSeriesFromDateTime(self, year, month, day, hour, minute, weekday):
        intervalYear = (year - 2006) + 1
        intervalHour = ((hour-1) % 12) + 1
        intervalMinute = ((minute-1) % 12) + 1
        intervalMonth = self.intervalMonth[month-1]
        intervalWeekday = self.intervalWeekday[weekday]
        intervalDay = ((day-1) % 12) + 1
        # time of day here is a value in range 0-3, with 0 indicating night, followed by morning, day, evening
        timeOfDay = int(hour/6) # divide 24 hours into 4 equal slices
        intervalTimeOfDay = self.intervalTimeOfDay[timeOfDay]
        # order of interval motifs: W, H, W, Mo, Da, Td, Mi, Td, Y (yes, more than one copy of W and Td)
        intervalList = [intervalWeekday, intervalHour, intervalWeekday, intervalMonth, intervalDay, intervalTimeOfDay, intervalMinute, intervalTimeOfDay, intervalYear]
        intervalSeries = []
        # deflate list of sublists and integers into one contiguous list of integers
        for item in intervalList:
            try:
                length = len(item)
                i = 0
                while i < length:
                    intervalSeries.append(item[i])
                    i += 1         
            except:
                intervalSeries.append(item)
        # send list to composition module and to GUI
        self.setChoraleIntervalSeries(intervalSeries)
        # make a string of the list
        intervalSeriesString = ''
        for item in intervalSeries:
            intervalSeriesString += (str(item) + ',')
        intervalSeriesString = intervalSeriesString[:-1] # get rid of the last comma
        self.updateRuleChoraleIntervalSeriesGUI(intervalSeriesString)

    ## Find available instrumentation and number of voices, depending on Flyndra installation input parameters
    #
    #  @param self The object pointer.
    #
    def makeChoraleInstrumentationAndVoices(self):
        '''
        The object of this long and hairy method is to update the number of voices active in ruleChorale,
        and to assign the wanted instrument to each voice.
        Finding the wanted number of voices and the wanted instruments is done via mapping of inputParameters to the Flyndre installation.
        If one of the wanted instruments is already active, it should remain active in the same voice.
        The object could probably have been coded much simpler.
        '''
        numVoices = int(self.makeChoraleNumVoices())
        instrumentList = self.makeChoraleInstrumentList()
        if instrumentList == []: 
            print 'WARNING: makeChoraleInstrumentationAndVoices: instrumentation list empty, instrumentation not updated'
            return # in the unlikely case that the list is empty, skip mapping
        instrumentListCopy = copy.copy(instrumentList)
        # remove unwanted instruments
        index = 0
        for item in self.ruleChoraleInstrumentsInVoices:
            if item != 0:
                instrumentInBothLists = 0
                for instrument in instrumentList:
                    if instrument == item : 
                        instrumentInBothLists = 1
                if instrumentInBothLists == 0:
                    self.ruleChoraleInstrumentsInVoices[index] = 0
            index += 1
        # sometimes clear the list of instruments, to enable changing instrumentations
        changeAll = random.random()
        if changeAll > 0.3:
            #print 'makeChoraleInstrumentationAndVoices: change static instruments activated'
            index = 0
            for item in self.ruleChoraleInstrumentsInVoices:
                self.ruleChoraleInstrumentsInVoices[index] = 0
        
        #
        # check how many instruments still left in self.ruleChoraleInstrumentsInVoices
        currentNumInstruments = 0
        for item in self.ruleChoraleInstrumentsInVoices:
            if item != 0:
                currentNumInstruments += 1
        # if (new) numVoices is less than number of instruments in self.ruleChoraleInstrumentsInVoices, remove any duplicates
        if numVoices < currentNumInstruments:
            for item in self.ruleChoraleInstrumentsInVoices:
                test = copy.copy(self.ruleChoraleInstrumentsInVoices)
                test.remove(item)
                for it in test:
                    if it == item:
                        self.ruleChoraleInstrumentsInVoices.remove(item)
        # if (new) numVoices is greater than currentNumVoices, make duplicates
        if numVoices > currentNumInstruments:
            instrumentListCopy = copy.copy(instrumentList)
            numDuplicates = numVoices - currentNumInstruments
            for i in range(numDuplicates):
                index = -1
                for item in self.ruleChoraleInstrumentsInVoices:
                    index += 1
                    if item == 0:
                        self.ruleChoraleInstrumentsInVoices[index] = random.choice(instrumentListCopy)
                        break
        # again, check how many instruments still left in self.ruleChoraleInstrumentsInVoices
        currentNumInstruments = 0
        for item in self.ruleChoraleInstrumentsInVoices:
            if item != 0:
                currentNumInstruments += 1
        if currentNumInstruments != numVoices:
            print 'debug statement for makeChoraleInstrumentationAndVoices: bug in instrumentation mapping ?', numVoices, currentNumInstruments, self.autoChorale, self.ruleChoraleInstrumentsInVoices
            return
        #
        # do the moving of vst instruments to hardcoded places/voices here, if wanted. e.g. moving Ssynth to voice 5.
        #
        
        # make a copy of the old self.autoChorale and update the current one
        self.oldAutoChorale = copy.copy(self.autoChorale)
        index = 0
        for item in self.ruleChoraleInstrumentsInVoices:
            if item != 0:
                self.autoChorale[index] = 1
                self.setChoraleVoiceInstrument(index, item)
            else:
                self.autoChorale[index] = 0
            index += 1

        #print 'ruleChoraleInstrumentation: numVoices, autoChorale, instruments', numVoices, self.autoChorale, self.ruleChoraleInstrumentsInVoices
        voice = 1
        for item in self.ruleChoraleInstrumentsInVoices:
            if item == 0:
                item = '---'
            # update gui
            if self.doUpdateGui == 1:
                self.gui.updateChoraleInstrument(voice, item)
            voice +=1
        

    ## Find available number of voices, depending on Flyndra installation input parameters
    #
    #  @param self The object pointer.
    #
    def makeChoraleNumVoices(self):
        '''
        The number of voices to be played is dependent on timeOfDay, moonIlluminated, weekday, timeOfYear.
        * Initialize at 1 voice 
        * Daytime, add max 0.9 voice during daytime
        * moonIlluminated(exponential), add max 1.2 voice
        * On Fridays and Saturdays, add max 1.0 voice
        * In spring (march, april, may), add max 1.2 voice
        * Summer (june, july, august), add max 0.7 voice
        * November, add 0.4 voice
        * Fractional number of voices used as weight in mapping, number truncated to int before used.
        * The lists of values are normalized, separate multiplicators are used to weigh the lists against each other for influence.
        * The values retreived from lists are multiplied with each other, then added.
        '''
        timeOfDayList = [[0,0.2], [6,0.2], [8,1.0], [10,0.6], [14,0.8], [19,0.7], [21,0.9], [23,0.2], [24,0.2]]
        timeOfDayValue = interpolate27List(timeOfDayList, self.hour)        
        # 1st/March = day 60, 1st/April = day 91, 1st/May = day 121, 1st/June = 152, 1st/Aug = 213, 
        # 1st/Sept = day 244, 3rd/Sept = 246, 1st/Nov = day 305, 24th/Dec = 358
        timeOfYearList = [[0,0.2], [60,0.3], [91,0.9], [121,1.0], [152,0.6], [213,0.6], [244, 0.4], 
                          [246, 0.9], [248,0.3], [305,0.2], [335, 0.3], [358,0.9], [361,0.2], [370,0.0]]
        timeOfYearValue = interpolate27List(timeOfYearList, self.yearday)
        weekdayList = [0.2, 0.4, 0.3, 0.5, 0.9, 1.0, 0.6]
        weekdayValue = weekdayList[self.weekday] 
        moonValue = (self.moonIlluminated*self.moonIlluminated) # exponential curve 
        numVoices = 1.1 + (timeOfDayValue*1.0) + (timeOfYearValue*1.0) + (weekdayValue*1.0) + (moonValue*1.1)
                        #(((timeOfDayValue*1.0) * (timeOfYearValue*1.0) * (weekdayValue*1.0) * (moonValue*1.0) * 3.2) 
        # print 'numVoices', numVoices
        if numVoices > 5.0 : numVoice = 5.0
        return numVoices

    ## Find the instruments to be used in the ruleChorale, depending on Flyndra installation input parameters
    #
    #  @param self The object pointer.
    #
    def makeChoraleInstrumentList(self):
        '''
        * fofZyne: only between hours 20.00 to 08.00, and sundays 11 to 13
        * fofVoice: all hours
        * Sviolin only between hours 20.00 to 23.00, and 11.00 to 14.00
        * Sviolin only if moonIlluminated > 0.5
        * Ssynth only when waterDirection = 1
        * Vib: not on wednesdays, only at odd hours (1,3,5...) 
        * Marimba: only when waterDirection = -1, not on saturdays or sundays
        * SinFM: only between 0 and 7, and between 12 and 14
        * Mboys: only between hours 03 to 11, sundays 11 to 13
        * Mflute: only between hours 6 to 10 and 18 to 21, only on odd yeardays
        '''
        fofZyne = 0        
        if self.hour >= 20 : fofZyne = 1
        if self.hour <= 8 : fofZyne = 1
        fofVoice = 1
        sViolin = 0
        if (20 <= self.hour <= 22) or (11 <= self.hour <= 13): sViolin = 1
        if self.moonIlluminated < 0.5: sViolin = 0
        sSynth = 0
        if self.waterDirection == 1: sSynth = 1
        vib = 0
        if (self.weekday != 2) and (self.hour%2 == 0): vib = 1
        marimba = 0
        if (self.weekday < 5) and (self.waterDirection == -1): marimba = 1
        sinFM = 0
        if (self.hour < 7) or (12 <= self.hour < 14): sinFM = 1
        mBoys = 0
        if ((self.weekday != 6) and (3 <= self.hour < 11)) or ((self.weekday == 6) and (11 <= self.hour < 13)) : mBoys = 1
        mFlute = 0
        if (self.yearday%2 == 0) and ((6 <= self.hour < 10) or (18 <= self.hour < 21)): mFlute = 1
        # take a list all melodic instruments, removin those that shall not be used
        instrumentList = copy.copy(self.melodicInstruments)
        if fofZyne == 0 : instrumentList.remove('fofZyne')
        if fofVoice == 0 : instrumentList.remove('fofVoice')
        if sViolin == 0 : instrumentList.remove('Sviolin')
        if sSynth == 0 : instrumentList.remove('Ssynth')
        if vib == 0 : instrumentList.remove('Vib')
        if marimba == 0 : instrumentList.remove('Marimba')
        if sinFM == 0 : instrumentList.remove('SinFM')
        if mBoys == 0 : instrumentList.remove('Mboys')
        if mFlute == 0 : instrumentList.remove('Mflute')

        # print 'instrumentList', instrumentList
        return instrumentList

    ## Makes a list of cloudPresets, depending on inputParameters for the Flyndre installation
    #
    #  @param self The object pointer.
    #
    def makeListOfCloudPresets(self):
        '''
        Select presets by keywords in preset file name
        keywords:
            v1, v2, v4 = number of voices, "cloud weight"
            bird, flyndr, cresc, sparse, nois, orig = types of clouds
        Cloud weight depends on 
                - relative temperature (v1 if colder, v2 if equal, v4 if hotter)
                - slight random deviation (0.2)
                - if e.g. v2: remove all v1 and v4 from list (this also saves (not remove) any clouds that does not have any of these keywords)
        Start with a base list of 2 clouds chosen from timeOfYear
            - bird in March - Sept
            - flyndr in Sept - April
            - orig always available
        When waterDirection = 1
            - add 1 cloud preset every 30 minutes
        When waterDirection = -1
            - remove 1 cloud preset every 30 minutes
        Cloud type depends on self.hour
        '''
        # list of all available presets
        presetList = copy.copy(self.cloudPlayer.loadedPresets)
        # decide what "weight" we want on the clouds
        relTemp = (self.temperature - self.temperatureAverage)
        if relTemp < -0.04 :    # seems like a narrow threshold, but this is relative temperature, approx 4 degrees celcius colder
            cloudWeightString = 'v1'
        elif relTemp > 0.04:
            cloudWeightString = 'v4'
        else:
            cloudWeightString = 'v2'
        # remove unwated cloud presets
        removeItems = ['v1', 'v2', 'v4']
        removeItems.remove(cloudWeightString)
        for item in presetList:
            for cw in removeItems:
                if cw in item:
                    presetList.remove(item)
        # make a list of cloud types to use as base, more presets are added and/or deleted in sync with the waterDirection
        baseTypes = ['orig']
        if self.month in [3,4,5,6,7,8,9]:
            baseTypes.append('bird')
        if self.month in [9,10,11,12,1,2,3,4]:
            baseTypes.append('flyndr')
        if (self.waterLevel < 0.01) and (self.waterDirection == 1): # clear list only at low tide
            #print 'partikkelCloud list list cleared at low tide'
            self.baseList =[] 
        # pick 2 presets to use as a base
        while len(self.baseList) < 2:
            new = random.choice(presetList)
            for item in baseTypes:
                if item in new:
                    self.baseList.append(new)
        # add one cloud preset every 30 minutes while water flows in, or when list is empty
        if ((self.waterDirection == 1) and (self.minute%30 == 0)) or (self.addPresetList == []):
            '''
            Cloud type depends on
            - bird: between hours 6 and 11, between hours 19 and 21
            - flyndra: between hours 6 and 9, between hours 18 and 21
            - cresc : between hours 9 and 15, between hours 20 and 22
            - nois : between hours 12 and 19
            - sparse : between hours 22 and 8, between hours 16 and 17
            - orig: between hours 8 and 14, between hours 17 and 18
            - fragment: monday, friday and sunday, plus
                    - between 19 and 23 hours every Tuesday (Lykkeliten)
                    - between 16 and 20 hours every Wednesday (babbel)

            '''
            #search for currently available presets and append one of them
            availablePresets = []
            for preset in presetList:
                addItem = 0
                if ('bird' in preset) and (self.hour in [6,7,8,9,10,19,20]): addItem = 1
                if ('flyndr' in preset) and (self.hour in [6,7,8,18,19,20]): addItem = 1
                if ('cresc' in preset) and (self.hour in [9,10,11,12,13,14,20,21]): addItem = 1
                if ('sparse' in preset) and (self.hour in [22,23,0,1,2,3,4,5,6,7,16]): addItem = 1
                if ('orig' in preset) and (self.hour in [8,9,10,11,12,13,17]): addItem = 1
                if ('fragment' in preset) and (self.weekday in [0,4,6]): addItem = 1
                if ('fragment' in preset) and (self.weekday == 1) and (19 <= self.hour < 23): addItem = 1
                if ('fragment' in preset) and (self.weekday == 2) and (16 <= self.hour < 20): addItem = 1
                if ('nois' in preset) and (self.hour in [12,13,14,15,16,17,18]): addItem = 1
                if ('nois' in preset) and (self.hour < 7): addItem = 0 # seems redumdant, but it's not because nois keyword might appear together with other keywords
                if addItem == 1:
                    availablePresets.append(preset)
            preset = random.choice(availablePresets)
            self.addPresetList.append(preset)
            #print 'debug: ******cloud preset add brach entered******', self.addPresetList
        # remove one cloud preset
        if ((self.waterDirection == -1) and (self.minute%30 == 0)) : # do every 30 minutes while water flows out
            this = random.choice(self.addPresetList)
            self.addPresetList.remove(this)
            #print 'debug: ******cloud preset remove brach entered******', self.addPresetList
        # write presets in use to disk, to be able to recall the preset list when restarting application
        presetListFile = open('cloudPresetList.txt', 'w+')
        for pset in self.addPresetList:
            presetListFile.write(pset + '\n') # update saved preset list, if restarting application is needed.
        presetListFile.close()
        # assemble base presets and added preset into one flat list
        cloudSequence = copy.copy(self.baseList)
        for preset in self.addPresetList:
            cloudSequence.append(preset)        
        return cloudSequence
        
    ## Take a list of cloud presets, insert interpolate and static presets and give each preset a duration
    #
    #  @param self The object pointer.
    #  @param cloudSequence The list of cloud presets
    #
    def makeCloudSequence(self, cloudSequence):
        '''
|       - interpolate length = longer in fall/winter/spring, longer even/night/morning, longer at low relative temperature
        - static length = longer in winter, longer at night, longer at waterLevel < 0.2 and at level > 0.8
        - preset length : longer on sunday and monday, short on friday and saturday, shorter on full moon
        - always same order in list to be returned: (start)interpolate- cloud-static-interpolate....cloud-static(end)
        - add a generous amount of static time at sequence end
        '''
        timeOfYearList = [[0,1.0], [60,0.9], [135, 0.0], [227, 0.0], [257, 0.2], [319, 1.0], [370,1.0]]
        timeOfDayList = [[0,1.0], [6,1.0], [11,0.0], [19,0.0], [23,1.0], [24,1.0]]
        interpolateTime = 2 + ((interpolate27List(timeOfDayList, self.hour)*8) + 
                               (interpolate27List(timeOfYearList, self.yearday)*8) + 
                               ((self.temperature-self.temperatureAverage) * -10))
        timeOfYearList = [[0,1.0], [70,0.0], [288,0.0], [335,1.0], [370,1.0]]
        timeOfDayList = [[0,1.0], [5,1.0], [8,0.0], [22,0.0], [23,1.0], [24,1.0]]
        staticTime = 1 + ((interpolate27List(timeOfDayList, self.hour)*8) + 
                          (interpolate27List(timeOfYearList, self.yearday)*8) + 
                          ((1-self.waterSpeed)*8))
        weekdayValues = [0.9, 0.5, 0.5, 0.5, 0.1, 0.0, 1.0]
        presetTime = 2 + ((weekdayValues[self.weekday]*10) + 
                          ((1-(self.moonIlluminated*self.moonIlluminated))*10) + # both exponential 
                          ((1-(self.moonIlluminated))*10))                       # and linear mapping
        outputSequence = ['interpolate, 3']
        index = 0
        for preset in cloudSequence:
            outputSequence.append(preset + ', ' + str(presetTime))
            if index < (len(cloudSequence) - 1): # do not append static and interpolate after the last cloud preset
                outputSequence.append('static, ' + str(staticTime))
                outputSequence.append('interpolate, ' + str(interpolateTime))
            index += 1
        # add a static preset with longer duration after the last cloud preset
        outputSequence.append('static, ' + str(staticTime*(1 + (random.random() * 1.5)))) # make the last duration up to 2.5 times longer
        return outputSequence

    ## Select a source waveform for each of the 4 particle wave generators
    # 
    #  @param self The object pointer.
    #  @param filelist The list of wave files to select from
    #    
    def makeWaveformSelection(self, filelist):
        # first, sort the available waves into separate lists by searching for keywords in the file names
        songWaves, otherWaves = self.mapAvailableCloudWaves(filelist)
        # song waves mapped to particle generator 1, if any songs avaliable
        #print 'songWaves', songWaves
        if songWaves == []:
            otherWaveToOne = 1
        else:
            wave1 = random.choice(songWaves) # there should normally be only one song in the list (if any), but choose in the rare case there is several
            otherWaveToOne = 0
        # other Waves distributed among the rest of the generators (and 1 if no song)
        # if less waves than needed, make copies until list long enough
        #print 'number of other waves:', len(otherWaves)
        while len(otherWaves) < (3 + otherWaveToOne):
            otherWaves.append(random.choice(otherWaves))
        # distribute waves
        wave4 = otherWaves.pop(otherWaves.index(random.choice(otherWaves)))
        wave3 = otherWaves.pop(otherWaves.index(random.choice(otherWaves)))
        wave2 = otherWaves.pop(otherWaves.index(random.choice(otherWaves)))
        if otherWaveToOne == 1:
            wave1 = otherWaves.pop(otherWaves.index(random.choice(otherWaves)))
        return wave1, wave2, wave3, wave4


    ## Mapping of specific wave files to specific days, months and times
    #  Returns two lists, one list of vocal songs, and on list of other waveforms
    #
    #  @param self The object pointer.
    #  @param The list of wave files to select from
    #
    def mapAvailableCloudWaves(self, filelist):
        songWaves = [] # list of songs appropriate for the current time
        otherWaves = [] # other waveforms appropriate for the current time
        for item in filelist:
            if '.wav' not in item: # process only wave files, not other files and not directories in file list
                continue
            mapped = 0 # test for waves not specifically mapped 
            if (self.weekday == 6) or (self.weekday == 1) or (self.weekday == 2):
                # between 19 and 23 hours every Sunday
                if ('FysteSong' in item) and (19 <= self.hour < 23) and (self.weekday == 6):
                    songWaves.append(item)
                # between 19 and 23 hours every Tuesday
                if ('Lykkeliten' in item) and (19 <= self.hour < 23) and (self.weekday == 1):
                    songWaves.append(item)
                # between 16 and 20 hours every Wednesday
                if ('babbel' in item) and (16 <= self.hour < 20) and (self.weekday == 2):
                    songWaves.append(item)
            else: # songs for every month played between 8 and 16 hours if the water level is aboce 0.6
                if (8 <= self.hour < 16) and (self.waterLevel > 0.6):
                    if (self.month == 1) and ('Januar' in item):
                        songWaves.append(item)
                    if (self.month == 2) and ('Februar' in item):
                        songWaves.append(item)
                    if (self.month == 3) and ('Mars' in item):
                        songWaves.append(item)
                    if (self.month == 4) and ('April' in item):
                        songWaves.append(item)
                    if (self.month == 5) and ('Mai' in item):
                        songWaves.append(item)
                    if (self.month == 6) and ('Juni' in item):
                        songWaves.append(item)
                    if (self.month == 7) and ('Juli' in item):
                        songWaves.append(item)
                    if (self.month == 8) and ('August' in item):
                        songWaves.append(item)
                    if (self.month == 9) and ('September' in item):
                        songWaves.append(item)
                    if (self.month == 10) and ('Oktober' in item):
                        songWaves.append(item)
                    if (self.month == 11) and ('November' in item):
                        songWaves.append(item)
                    if (self.month == 12) and ('Desember' in item):
                        songWaves.append(item)
            # always add waves containing 'Zyne', consider these a bottom line if no other waves gets mapped
            if ('Zyne' in item):
                otherWaves.append(item)
            # add waves containing 'Vib' when current time between 9 and 13 hours or between 20 and 01 hours    
            if ('Vib' in item) and ((9 <= self.hour < 13) or (self.hour >= 20) or (self.hour < 1)):
                otherWaves.append(item)
            # in a similar fashion, map other wave file names to different hours 
            if ('Dist' in item) and ((21 <= self.hour < 24) or (14 <= self.hour < 16)):
                otherWaves.append(item)
            if ('Back' in item) and ((self.hour >= 22) or (self.hour < 6)):
                otherWaves.append(item)
            if ('etuda' in item) and (10 <= self.hour < 18):
                otherWaves.append(item)
            if ('sculpt' in item) and ((self.hour < 2) or 
                                       (8 <= self.hour < 10) or 
                                       (13 <= self.hour < 17) or 
                                       (self.hour == 20)):
                otherWaves.append(item)
            if ('Piano' in item) and ((7 <= self.hour < 11) or (18 <= self.hour < 22)):
                otherWaves.append(item)
            if ('efx' in item) and ((14 <= self.hour < 18) or
                                    (self.hour == 22) or 
                                    (self.hour == 10)):
                otherWaves.append(item)
        return songWaves, otherWaves    
            
            
    ## Make a selection of sounds to use for the randPlay module, update rplay.soundList
    #
    #  @param self The object pointer.
    #    
    def makeRplaySoundSelection(self):
        '''
        - Noise : torsdager
        - Bass : mellom klokka 18 og 22, og hele lørdag
        - water : mellom klokka 23 og 07
        - Clock: mandager
        - Coag: tirsdager
            - CoagSpacey hver dag mellom klokka 21 og 22
        - efx: mellom klokka 13 og 15, og mellom 19 og 21
        - hit : kun fredag og lørdag mellom 21 og 24 
        - paper : kun mandager mellom klokka 9 og 12
        - Pottery : mellom klokka 15 og 18
        - Tick : base (alltid)
        - Tone :
            - +Vib (10) onsdager
            - +Pno (4) fredager
            - +Mar (5) lørdager og søndager
            - +Soldr (3) lørdager
            - +Git (1) fredager
            - +Ws (1) søndager
        - walk : søndager
        - wood : søndager 
        self.weekday range 0 (monday) to 6 (sunday)
        '''
        soundList = []
        filePool = self.rplay.getSoundFileList()
        for item in filePool:
            if ('Noise' in item) and (self.weekday == 3):
                soundList.append(item)
            if ('Bass' in item) and (18 <= self.hour < 22):
                soundList.append(item)
            if ('water' in item) and ((self.hour >= 23) or (self.hour < 7)):
                soundList.append(item)
            if ('Clock' in item) and (self.weekday == 0):
                soundList.append(item)
            if ('Coag' in item) and ('Spacey' not in item) and (self.weekday == 1):
                soundList.append(item)
            if ('CoagSpacey' in item) and (21 <= self.hour < 22):
                soundList.append(item)
            if ('efx' in item) and ((13 <= self.hour < 15) or (19 <= self.hour < 21)):
                soundList.append(item)
            if ('hit' in item) and ((4 <= self.weekday <=5) and (self.hour >= 21)):
                soundList.append(item)
            if ('paper' in item) and (9 <= self.weekday < 12):
                soundList.append(item)
            if ('Pottery' in item) and (15 <= self.hour < 18):
                soundList.append(item)
            if ('Tick' in item):
                soundList.append(item)
            if ('Tone' in item):
                if ('Vib' in item) and (self.weekday == 2):
                    soundList.append(item)
                if ('Pno' in item) and (self.weekday == 4):
                    soundList.append(item)
                if ('Mar' in item) and (5 <= self.weekday <= 6):
                    soundList.append(item)
                if ('Soldr' in item) and (self.weekday == 5):
                    soundList.append(item)
                if ('Git' in item) and (self.weekday == 4):
                    soundList.append(item)
                if ('Ws' in item) and (self.weekday == 6):
                    soundList.append(item)
            if ('walk' in item) and (self.weekday == 6):
                soundList.append(item)
            if ('wood' in item) and (self.weekday == 6):
                soundList.append(item)
        #print 'rPlay soundlist', soundList
        self.rplay.soundList = soundList
    
    
    ## Updates each module's score, the score decides if the module should be active or not. Modules are also ranked as "master" or "secondary" based on this score.
    #  Treat all modules as members of a "pool", and the rules are:
    #  1. If the module was used as the previous master module, subtract 2.5 from it's score
    #  2. If the module is currently used as master, subtract 2 from it's score
    #  3. If the module is currently used as secondary, subtract 1 from it's score
    #  4. If the module is not currenty used, add 1.7 to it's score
    #  5. inputParameters might modify the scores for individual modules to create temporary bias
    #
    #  @param self The object pointer.
    #
    def updateModuleScore(self):
        index = 0
        for item in self.moduleScoreList:
            if item[1] == self.previousMasterModule: # rule 1
                self.moduleScoreList[index][0] -= 2.5
            if item[1] == self.modulesActiveList[0]: # if currentMaster, rule 2
                self.moduleScoreList[index][0] -= 2
            if item[1] == self.modulesActiveList[1]: # if current secondary, rule 3
                self.moduleScoreList[index][0] -= 1
            for it in self.modulesActiveList: # if not used, rule 4
                notUsed = 1
                if it == item[1]:
                    notUsed = 0
            if notUsed == 1:
                self.moduleScoreList[index][0] += 1.7
            if item[1] == 'partikkelCloud': # rule 5, inputParameters
                self.moduleScoreList[index][0] += (self.lightIntensity - self.lightAverage) * 3
            if item[1] == 'ruleChorale': # rule 5, inputParameters
                self.moduleScoreList[index][0] += (self.temperature - self.temperatureAverage) * 3
            if item[1] == 'tws': # rule 5, inputParameters
                self.moduleScoreList[index][0] += (self.waterSpeed * 0.1)
            if item[1] == 'randPlay' : # rule 5, inputParameters
                self.moduleScoreList[index][0] += (self.waterLevel * 0.1)
            index += 1
        #print 'eventCaller.updateModuleScore ', self.moduleScoreList

     
    ## Finds which modules should be active based on a module score, 
    #  activate or deactivate modules as needed, 
    #  update a list of currently active modules   .
    #
    #  @param self The object pointer.
    #
    def updateModulesActive(self):
        timeOfDayList =[[0,0.0], [6,0.0], [11,1.0], [13,0.5], [15,0.7], [16,0.4], [21,1.0], [23,0.0], [24,0.0]]
        timeOfDayValue = interpolate27List(timeOfDayList, (self.hour + (self.minute/60.0)))
        self.numModulesActive = 1.5 + int((self.moonIlluminated*0.9) + (timeOfDayValue*0.9) + (random.random()*0.8))
        #print 'eventCaller.updateModulesActive.numModulesActive ', self.numModulesActive
        alist = []
        for item in self.moduleScoreList:
            score, name = item
            #score += random.random() * 0.01 # differentiate between candidates with even score
            alist.append([score, name])
        alist.sort()
        alist.reverse()
        # remove unwanted modules from alist
        while len(alist) > self.numModulesActive:
            alist.pop(-1)
        alistOfModuleNames = []
        for item in alist:
            alistOfModuleNames.append(item[1])
        #print 'alistOfModuleNames', alistOfModuleNames
        #print 'self.modulesActiveList', self.modulesActiveList
        for item in self.modulesActiveList:
            if item not in alistOfModuleNames: #if a currently active module is not in the list of wanted modules,  
                self.moduleStop(item) # stop it
        # then start any wanted modules not currently active, and update the list of currently active modules
        theListOfRoles = ['master', 'secondary', 'additional', 'additional']
        index = 0
        for item in alistOfModuleNames:
            self.moduleStart(item, theListOfRoles.pop(0))
            self.modulesActiveList[index] = item
            index += 1
        while index < len(self.modulesActiveList):
            self.modulesActiveList[index] = 'none'
            index += 1
        # update previous master module
        self.previousMasterModule = self.modulesActiveList[0]
            
        print 'eventCaller.updateModulesActive ', self.modulesActiveList, time.localtime()


    ## Starts a named composition module and set it's group level according to it's role as "master", "secondary" or " additional"
    #  If the module is already active, only it's parameters are updated (level for all modules, voices playing for ruleChorale).
    #
    #  @param self The object pointer.
    #  @parame name The name of the module
    #  @param role The compositional role of the module, affects voice group level
    #
    def moduleStart(self, name, role):
        #print 'eventCaller.moduleStart: ', name, role
        # set level according to role
        level = 0.32
        if role == 'master': level = 1.0
        if role == 'secondary' : level = 0.65
        #level = 0.4
        #if role == 'master': level = 1.0
        #if role == 'secondary' : level = 0.8

        # start module if needed, then set level
        if name == 'tws':
            if name not in self.modulesActiveList: # if it's not already active, start it
                #print 'start tws'
                self.autoPhiSemTrig = 1
                self.tidalNoise(1)
            voiceGroup = [9]
        if name == 'randPlay':
            if name not in self.modulesActiveList:
                #print 'start randPlay'
                self.setRandPlayerContinueFlag(1)
                self.startRandplayer()
            voiceGroup = [11]
        if name == 'partikkelCloud':
            if name not in self.modulesActiveList:
                #print 'start partikkelCloud'
                self.setCloudSequenceContinueFlag(1)
                self.cloudVolume('on')
                self.cloudSequencePlay()                
            voiceGroup = [10]
        if name == 'ruleChorale':
            # start or stop voices as given in self.autoChorale compared to list of currently active voices
            voice = 0
            for item in self.autoChorale:
                if item == 1:
                        #print 'chorale start voice ', voice
                        self.startChorale(voice, basePitch=60)
                else:
                    self.stopChorale(voice)
                voice += 1
            voiceGroup = [1,2,3,4,5]
        # set volume for voice groups according to "role" in mix (master, secondary, additional)
        for vgr in voiceGroup:
            time = 5
            self.csMessages.interpolateControlToCsound("Level", level, time, vgr)
    
    
    ## Stops a named composition module
    #
    #  @param self The object pointer.
    #  @parame name The name of the module
    #
    def moduleStop(self, name):
        #print 'eventCaller.moduleStop: ', name
        if name == 'tws':
            self.autoPhiSemTrig = 0
            self.tidalNoise(0)
        if name == 'randPlay':
            self.setRandPlayerContinueFlag(0)
        if name == 'partikkelCloud':
            self.cloudVolume('off')
            self.setCloudSequenceContinueFlag(0)
        if name == 'ruleChorale':
            self.stopChorale('all')


    ## Sets parameters for the Tidal Water Sound composition module
    #
    #  @param self The object pointer.
    #  @param paramName The name of the parameter type to be set
    #  @param value The value to set it to
    #
    def setTWSparameter(self, paramName, value):
        if paramName == 'waterSpeed':
            self.tws.waterSpeed = value
        elif paramName == 'waterLevel':
            self.tws.waterLevel = value
        elif paramName == 'waterDirection':
            self.tws.waterDirection = value
        elif paramName == 'beadSize':
            self.tws.beadSize = value
        elif paramName == 'density':
            self.tws.density = value
        elif paramName == 'decay':
            self.tws.decay = value
        elif paramName == 'brightness':
            self.tws.brightness = value
        elif paramName == 'pitchSpread':
            self.tws.pitchSpread = value
        elif paramName == 'noiseVariance':
            self.sendControlToCsound("TwsNoiseVariance", value)
        elif paramName == 'noiseFreq':
            self.sendControlToCsound("TwsNoiseFreq", value)
        elif paramName == 'glissSpeed':
            self.sendControlToCsound("TwsFilterGlissSpeed", value)
        else:
            print 'eventCaller.setTWSparameter: unknown parameter name'
        

    ## Receive sensor data from sensorInterface module
    #
    #  @param self The object pointer
    #  @param sensorName The name of the sensor channel
    #  @param value The value of the sensor at this channel
    #
    def setSensorData(self, sensorName, value):
        if sensorName == 'temperature': 
            if value < 32768: 
                temperatureNormalized = value/512.0
                self.temperatureCelsius = value/16.0
            else: # conversion from unsigned to signed
                temperatureNormalized = (value-65536)/512.0
                self.temperatureCelsius = (value-65536) / 16.0 
            self.temperature = temperatureNormalized
            # update gui
            if self.doUpdateGui == 1:
                self.gui.updateInputParameter('temperature', self.temperatureCelsius)
        if sensorName == 'light': 
            lightIntensity = value/1024.0
            self.lightIntensity = lightIntensity# * lightIntensity # exponential scale
            # update gui
            if self.doUpdateGui == 1:
                self.gui.updateInputParameter('lightIntensity', value/1024.0)
        if sensorName == 'audience': 
            if self.audienceSensorActivated == 1:
                if (value < 10 ) and (self.audienceSensor == 1):
                    self.setExstreamerVolume('decrease')
                    self.audienceSensor = 0
                if (value > 1000) and (self.audienceSensor == 0):
                    self.setExstreamerVolume('increase')
                    self.audienceSensor = 1

    ## Delete any exstreamer volume change events pending in the timed queue
    #
    #  @param self The object pointer
    #
    def deleteExstreamerVolumeFromTimedQueue(self):
        for event in self.theTimeSeconds.queue:
            if 'exstreamerVolume' in event[1]:
                self.theTimeSeconds.queue.remove(event)

    ## Update volume on the barix exstreamer via the sensorInterface module.
    #  The volume can be increased (fast) or decreased (slow)
    #
    #  @param self The object pointer
    #  @param direction The direction of volume change, 'increase' or 'decrease'
    #
    def setExstreamerVolume(self, direction):
        self.deleteExstreamerVolumeFromTimedQueue()
        if direction == 'increase': 
    		deltaTime = 0.2 # fast increase
    		self.sensorInterface.exstreamerVolume += 1
    		if self.sensorInterface.exstreamerVolume < 20:
    			self.theTimeSeconds.insertQueueWithOffset(deltaTime, ['exstreamerVolume', 'increase'])
    	if direction == 'decrease':
    		deltaTime = 6   # slow decrease, e.g. 6 seconds * 20 volume steps = 120 seconds total fade
    		self.sensorInterface.exstreamerVolume -= 1
    		if self.sensorInterface.exstreamerVolume > 4: # do not fade all the way to zero, leave a little volume on
    			self.theTimeSeconds.insertQueueWithOffset(deltaTime, ['exstreamerVolume', 'decrease'])
        print 'exstreamer volume', self.sensorInterface.exstreamerVolume


    ## Set application in idle or active state. This relates only to master volume for the audio out.
    #  When set to idle state, the volume is faded down to a low value and stays at that value.
    #  When set to active state, the volume changes during the time of day, high volume at daytime, low volume at night.
    #
    #  @param self The object pointer.
    #  @param state The value for idle state ('idle' or 'active')
    #
    def setApplicationIdleState(self, state):
        print 'application set to', state, 'state'
        self.applicationIdleState = state
        if state == 'active':
    	    self.theTimeSeconds.insertQueueWithOffset(0, ['masterVolume', 'increase'])
        if state == 'idle':
    	    self.theTimeSeconds.insertQueueWithOffset(0, ['masterVolume', 'decrease'])
            
    ## Fade audio master volume up or down by repeatedly putting an event into the timed queue until the high or low level is reached.
    #
    #  @param self The object pointer.
    #  @param direction The durection ('increase' or 'decrease') of the level fade
    #
    def fadeAudioMasterVolume(self, direction):
        maxVolume = 1.0
        minVolume = 0.1
        if ((direction == 'increase') and (self.masterAudioLevel < maxVolume)) or ((direction == 'decrease') and (self.masterAudioLevel > minVolume)):
            deltaTime = 0.1
            if direction == 'increase': change = 0.02
            if direction == 'decrease': change = -0.02
            self.masterAudioLevel += change
            self.sendControlToCsound('MasterLevel', self.masterAudioLevel)        
            self.gui.updateMasterLevel(self.masterAudioLevel)
            self.theTimeSeconds.insertQueueWithOffset(deltaTime, ['masterVolume', direction])

    ## Handling of events output from queue, called from theTime.
    #
    #  @param self The object pointer.
    #  @param event The event to be parsed.
    #
    def parseEvent(self, event):
        #print 'eventCaller.parseEvent', event
        eventType = event[0]
        data = event[1:]
        if eventType == 'csoundEvent':
            print 'not implemented ? '
            #self.eventCaller.csoundEventGeneric(data)
        if eventType == 'markovMel':
            voice, seed, paramType, prevPitch, prevIndex = data[0:]
            self.playMarkovMel(voice, seed, paramType, prevPitch, prevIndex)
        if eventType == 'markovMelPitchNotInUse':
            voice = data[0]
            self.markovMel.pitchClassesInUse[voice] = -1
        if eventType == 'tidalPhiSem':
            self.tidalPhiSem()
        if eventType == 'simpleChorale':
            voice,basePitch, mutationType, seriesIndex, remainingRhythm, formant = data    
            self.choraleEvent(voice, basePitch, mutationType, seriesIndex, remainingRhythm, formant)
        if eventType == 'simpleChoralePitchNotInUse':
            voice = data[0]
            self.chorale.pitchClassesInUse[voice] = -1
            # print 'updated choralpitches in use', self.chorale.pitchClassesInUse
            # print 'type:', type
        if eventType == 'cloudSegment':
            parameter, segment = data[1:]
            self.cloudSegment(parameter, segment)
        if eventType == 'cloudSequence':
            self.cloudSequencePlay()
        if eventType == 'eachMinute':
            self.eachMinute()
        if eventType == 'randPlay':
            self.startRandplayer()
        if eventType == 'audioWriteToDisk':
            self.audioWriteToDisk()
        if eventType == 'exstreamerVolume':
            self.setExstreamerVolume(data[0])
        if eventType == 'masterVolume': 
            self.fadeAudioMasterVolume(data[0])



    ## Set the csoundVstPluginsReady flag to 1, this is called from csound when loading is complete
    #
    #  @param self The object pointer.
    #  @param bogus An unused parameter, needed because csound's pycall expect there to be at least one argument to a function call
    #
    def setCsoundVstPluginsReady(self, bogus):
        self.csoundVstPluginsReady = 1
        print 'eventCaller.csoundVstPluginsReady set to 1'
       
    ## Set the csoundVstPluginBanksReady flag to 1, this is called from csound when loading is complete
    #
    #  @param self The object pointer.
    #  @param bogus An unused parameter, needed because csound's pycall expect there to be at least one argument to a function call
    #
    def setCsoundVstPluginBanksReady(self, bogus):
        self.csoundVstPluginBanksReady = 1
        print 'eventCaller.csoundVstPluginBanksReady set to 1'

    ## Schedule an audioWriteToDisk event, used for sampling the applications audio output to disk at random intervals, creating a library of output history
    #
    #  @param self The object pointer.
    #  @param timeOffset The minimum delta time before next write to disk
    #
    def scheduleAudioWriteToDisk(self, timeOffset=0):
        delta = timeOffset + (random.random()*(86400-timeOffset)) # delta in range (timeOffset to 86400). 86400 = 24 hours
        print 'audio write to disk scheduled in %i seconds' %delta
        self.theTimeSeconds.insertQueueWithOffset(delta, ['audioWriteToDisk', 0])
        self.audioWriteToDiskPending = 1


    ## Perform an audioWriteToDisk, writing a 1-minute audio clip of the application's audio output to disk. File name based on date and time.
    #  At the same time write an XML file with sensor values, using the same date and time filename as the audio file.
    #
    #  @param self The object pointer.
    #
    def audioWriteToDisk(self):
        # write audio file
        fileTime = time.localtime()[:5] # date and time, precision up to minute
        fileTimeString = ''
        for item in fileTime:
            fileTimeString += (str(item) + '_')
        fileName = 'FlyndraOutput_' + fileTimeString[:-1] + '.wav'
        self.csMessages.audioWriteToDisk(fileName)
        self.audioWriteToDiskPending = 0
        # write xml file
        xFileName = fileName[:-4] + '.xml'
        self.writeXmlFile(xFileName)
        
        
    ## Initializes values that need initialization.
    #
    #  @param self The object pointer.
    #
    def initValues(self):
        # Let's give the other threads a second to get started before setting the values
        #time.sleep(1)
        
        # get a list of sound files to load
        filelist = self.getCloudWavefileNames()
        self.gui.updateCloudWaveComboBox(filelist)

        self.cloudPlayer.loadCloudPresetsFromFile()
        self.updateGuiWithCloudPresetNames()
        self.twc.readTidalFile()
        self.mpc.readMoonPhaseFile()

        
        # Sets the master level to 50%
        self.csMessages.sendControlToCsound("MasterLevel", 1.0)
        
        # load sound files for partikkel
        for f in filelist:
            if f.find('.wav') >= 0:
                justSomeInitWave = f # just pick the last wave file in the list to have a valid wave when starting particle generator
                self.csMessages.createAudioFileFtable(f)
                while self.csound.GetChannel(f) == 0:   # wait until csound is done loading the sound file before doing anything else
                    time.sleep(0)
        # load sound files for randPlayer
        for f in self.rplay.getSoundFileList():
            self.csMessages.createAudioFileFtableDeferredSize(f)
            self.rplay.soundList.append(f)
            while self.csound.GetChannel(f) == 0:   # wait until csound is done loading the sound file before doing anything else
                time.sleep(0)
        # init particleWave chn channels
        self.cloudWaveSelect(1, justSomeInitWave)
        self.cloudWaveSelect(2, justSomeInitWave)
        self.cloudWaveSelect(3, justSomeInitWave)        
        self.cloudWaveSelect(4, justSomeInitWave)
        
        # start always on instruments in Csound
        scoreLength = 1382400 # 16 days, a reasonably safe value less than the theoretical maximum of 56 days if kr=441
        #self.csMessages.csoundEventGeneric([21, 0, scoreLength])    #; midi handling
        self.csMessages.csoundEventGeneric([1104, 0, scoreLength])  #; bead wave delay for tidal water sound
        
        self.csMessages.csoundEventGeneric([1030, 0, scoreLength])  #; fofVoice formant control
        self.csMessages.csoundEventGeneric([1031, 0, scoreLength, 1])   #; fofVoice always on, voice group set to 1 for ruleChorale voice 1
        self.csMessages.csoundEventGeneric([1032, 0, scoreLength, 2])   #; soft fofVoice always on, voice group set to 2 for ruleChorale voice 2
        self.csMessages.csoundEventGeneric([1033, 0, scoreLength, 3])   #; soft fofVoice always on, voice group set to 3 for ruleChorale voice 3
        self.csMessages.csoundEventGeneric([1034, 0, scoreLength, 4])   #; fofVoice always on, voice group set to 4 for ruleChorale voice 4
        self.csMessages.csoundEventGeneric([1035, 0, scoreLength, 5])   #; fofVoice always on, voice group set to 5 for ruleChorale voice 5
        
        # tws module assigned to voice group 9 elsewhere
        
        self.csMessages.csoundEventGeneric([1203, 0, scoreLength, 10]) # 4 voice partikkel cloud, voiceGroup set to 10 for partikkelCloud
        self.csMessages.csoundEventGeneric([1210, 0, scoreLength, 10]) # 4 voice partikkel cloud, voiceGroup set to 10 for partikkelCloud
        self.csMessages.csoundEventGeneric([1211, 0, scoreLength, 10]) # 4 voice partikkel cloud, voiceGroup set to 10 for partikkelCloud
        self.csMessages.csoundEventGeneric([1303, 0, scoreLength, 11]) # randPlayer delay effect
        self.csMessages.csoundEventGeneric([1304, 0, scoreLength, 11]) # randPlayer reverb effect
        self.csMessages.csoundEventGeneric([9899, 0, scoreLength])  #; reverb 
        
        self.csMessages.csoundEventGeneric([9999, 0, scoreLength])  #; audio out

        # start voice groups
        self.makeVoiceGroup(1, 1, 0.5, 0.6) # start voice group 1, output level of 0.5, reverb send 0.6
        self.makeVoiceGroup(1, 2, 0.5, 0.6) # start voice group 1, output level of 0.5, reverb send 0.6
        self.makeVoiceGroup(1, 3, 0.5, 0.6) # start voice group 1, output level of 0.5, reverb send 0.6
        self.makeVoiceGroup(1, 4, 0.5, 0.6) # start voice group 1, output level of 0.5, reverb send 0.6
        self.makeVoiceGroup(1, 5, 0.5, 0.6) # start voice group 1, output level of 0.5, reverb send 0.6
        self.makeVoiceGroup(1, 6, 0.5, 0.1) # start voice group 1, output level of 0.5, reverb send 0.1
        self.makeVoiceGroup(1, 7, 0.5, 0.1) # start voice group 1, output level of 0.5, reverb send 0.1
        self.makeVoiceGroup(1, 8, 0.5, 0.1) # start voice group 1, output level of 0.5, reverb send 0.1
        self.makeVoiceGroup(1, 9, 0.5, 0.1) # start voice group 1, output level of 0.5, reverb send 0.1
        self.makeVoiceGroup(1, 10, 0.5, 0.1) # start voice group 1, output level of 0.5, reverb send 0.1
        self.makeVoiceGroup(1, 11, 0.5, 0.1) # start voice group 1, output level of 0.5, reverb send 0.1
        
        # initiate automation processes (always on)
        #print 'waiting for disk read of presets and data'
        self.scheduleAudioWriteToDisk(120) # do a audio write to disk some time after 120 seconds running time
        self.eachMinute()

        self.sensorInterface.start()
        #print 'sensor interface not started'
        
        print '*** Application initialized ok ***' 

    ## Set the current GUI context
    #
    #  @param self The object pointer.
    #  @param gui Instance of our current GUI.
    #
    def setGui(self, gui):
        self.gui = gui
        
    ## Set the current MIDI control module
    #
    #  @param self The object pointer.
    #  @param gui Instance of our MIDI control module
    #
    def setMidiControl(self, midi):
        self.midiControl = midi


    ## Start misc system threads.
    #
    #  @param self The object pointer.
    #
    def startThreads(self):
        # start csound
        self.csRoutine.runCsound() 
        # start timed queue
        self.theTime.start()
        self.theTimeSeconds.start()
        # sensor interface thread started in initValues()        

    ## Stop running threads.
    #
    #  @param self The object pointer.
    #
    def stopThreads(self):
        self.sensorInterface.stop() 
        self.csRoutine.stop()
        self.theTimeSeconds.stop()
        self.theTimeSeconds.join()
        self.theTime.stop()
        self.theTime.join()
        
        
