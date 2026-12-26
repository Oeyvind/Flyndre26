#!/usr/bin/python
# -*- coding: latin-1 -*-

##\file markovMelody.py
##\brief Generate note events based on an aggregate of candidates for the next event.
##\author Øyvind Brandtsegg


# cross correlation: generate a pool of candidates for the next event,
# filter the candidates by using criteria related to different parameters of the event.
# For example: generate candidates based on a markov process using the pitch parameter,
# then cross correlate with "delta time" parameter, choosing the event that has the shortest delta time.

import random
import markovLib
import copy
from eventListHandler import *
from util.listOperations import *


## Generate note events based on an aggregate of candidates for the next event.
#  The candidates are collected from a database of events.
#  A markov process might be used to find these candidates in the database, or some other process might yield a collection of candidates.
#  The pitch parameter is central to this module, as it generates melodies, pitch might be a result of generating specific pitches,
#  or from generating specific intervals (melodic interval from previous note in melody).
#  The candidates has a index reference that makes it possible to look up that event in the original database melody.
#  Further filtering is done via examination of other parameters stored with the event in the database,
#  this parameter might be "event significance", "phrase position", "duration", "timestamp", and possibly others.
#  The filtering is done via weighted rules for preferred behaviour of these other parameters.
#  Weighted rules is also applied to the parameter itself (pitch), regarding voice leading, harmony with other simultaneous notes etc.
#
class MarkovMelody:
    

    ## The constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        self.markovPitch = markovLib.MarkovLib()
        self.markovInterval = markovLib.MarkovLib()
        self.inputHistory = {} # store input events with index, for analysis and retrieval
        self.outputHistory = [] # stores the 10 last events output
        self.markovOrder = 1
        self.voiceRange = [55,75]   # low and hi pitch range limits for melody
        self.voiceRangeBorder = 7   # number of semitones in a soft border on the pitch range limits, "pitch gravity field"
        self.pitchClassesInUse = [-1,-1,-1,-1,-1,-1,-1,-1,-1,-1] # can use up to ten voices, expandable
        self.harmonicIntervalScore = [[0, 0], # format of :interval, score
                                      [1, 1], # minor second
                                      [2, 1], # major second
                                      [3, 4], # minor third
                                      [4, 4], # major third
                                      [5, 3], # etc
                                      [6, 0],
                                      [7, 3],
                                      [8, 4],
                                      [9, 4],
                                      [10, 1],
                                      [11, 1]]

        # rule scores
        self.eventSignificanceScore = 1.0 # *master*, related to the event Significance of events belonging to a specific song or segment
        self.indexFollowScore = 1.0 # score for "next index", tendency towards playing the original melody
        self.outOfRangeScore = -3.0 # penalty for melody notes out of specified pitch range
        self.harmonicScore = 1    # *master* related to self.harmonicIntervalScore, how much emphasis is placed on harmonic relations 
        
        self.autoNextEventMarkov = [0, 0, 0]
        
        self.eventListFormat = ['channel', 'pitch', 'velocity', 'delta', 'duration']

        self.eventListFormat.append('songMarker')    # this is in fact both a marker (a string when a new song or segment starts)
                                                # and an index (each event in a segment is indexed, starting at 1 for the second event in a segment)
        self.eventListFormat.append('phrasePosition')
        self.eventListFormat.append('phraseLength')
        self.eventListFormat.append('eventSignificance')
        self.eventListFormat.insert(self.eventListFormat.index('velocity'), 'interval')   # insert interval parameter before velocity in the list of event parameters

        
        #Send a reference of itself to eventListHandler
        #eventListHandler.markovMel = self
        
        self.eventListHandler = EventListHandler(self.eventListFormat, self)


    ## Keep a list of the 10 last events output from the crosscorrelation process.
    #  Enables cross correlation in relation to parameter history,
    #  e.g. "move towards higher register", or "prefer values higher than the average of the last 10"
    #
    #  @param self The object pointer.
    #  @param event <description of event>
    #
    def updateOutputHistory(self, event):
        self.outputHistory.append(event)
        if len(self.outputHistory) > 10:
            self.outputHistory.pop(0)

    
    ## Return the last output event (newest previous output).
    #
    #  @param self The object pointer.
    #
    def getLastOutput(self):
        self.outputHistory[-1]

    
    ## Create a collection of candidates for the next event,
    #  choose one based on cross correlation criteria.
    #  The arguments parameter, tendency and compvalue are used for the crossCorrelation function and are described there.
    #
    #  @param self The object pointer.
    #  @param voice Voice number, for multiple simultaneous voices.
    #  @param paramFunc paramFunc selects interval or pitch based markov process
    #  @param seed <description of seed>. Default = None
    #  @param prevIndex <description of prevIndex>. Default = 'None'
    #  @param prevPitch <description of prevPitch>. Default = 60.
    #  @param pool <description of pool>. Default = 'markov'
    #  @return <description of return>
    #
    def selectOneEvent(self,
                       voice, # voice number, for multiple simultaneous voices
                       paramFunc, # paramFunc selects interval or pitch based markov process
                       seed=None,
                       prevIndex = 'None',
                       prevPitch = 60,
                       pool='markov',
                       voiceRangeScore='None',
                       indexFollowScore='None'):
        # if seed is none, fall back to zeroeth order markov chain to get started
        if seed in [None, (None,None), (None,None,None)]:
            pool = 'all'

        # start at beginning if no prevIndex specified (normally happens only the first time the function is called)
        if prevIndex == 'None':
            prevIndex = -1

        # candidates will be a dictionary where index is the key and event is the value    
        if pool == 'markov':
            candidates = self.markovCandidates(paramFunc,seed)
        elif pool == 'all':
            candidates = self.inputHistory
        else:
            candidates = None # other processes for generating candidates here

        # rules processing in here
        scoreDict = {}  # the score dictionary will have index as key and score as value
        for key in candidates.keys():
            scoreDict[key] = 0  # initialize the scoreDict

        # event significance score
        scoreDict = self.getEventSignificanceScore(candidates, scoreDict)
        # index related score
        scoreDict = self.getIndexScore(candidates, scoreDict, prevIndex, voice, indexFollowScore)
        # pitch range related score
        scoreDict = self.getRangeScore(candidates, scoreDict, prevPitch, paramFunc, voiceRangeScore)
        #insert: harmony score (enkel, som i ruleChorale) * master
        scoreDict = self.getHarmonicScore(candidates, scoreDict, prevPitch, paramFunc, voice)

        # find events with highest score
        keylist =[]
        valuelist =[]
        for key,value in scoreDict.iteritems():
            keylist.append(key)
            valuelist.append(value)
        maxIndices = findAllMaximum(valuelist)
        selectedIndices =[]
        for index in maxIndices:
            selectedIndices.append(keylist[index])
        # make new dictionary with only the selected events
        selectedCandidates = {}
        for index in selectedIndices:
            selectedCandidates.setdefault(index, candidates[index])

        # output handling
        if selectedCandidates == None or len(selectedCandidates) == 0:
            self.updateOutputHistory(None)
            print 'crosscorr, NO EVENTS'
            return None
        else:
            # if still more than one candidate, select randomly
            index, event = self.pickOne(selectedCandidates)
            #print 'crosscorr, %i candidates' %len(selectedCandidates), event
            
        return index, event

    
    ## Get a list of [value,index] candidates from the markov process,
    #  or other process that returns candidates in the format [[val,index], [val,index]..].
    #  Return a list of events (from self.inputHistory) corresponding to the value candidates.
    #
    #  @param self The object pointer.
    #  @param markovParm <description of markovParm>
    #  @param seed <description of seed>
    #  @return The markov candidates.
    #
    def markovCandidates(self, markovParm, seed):
        candidates = {}
        try:
            for candidate in markovParm.getCandidatesDynamicOrder(seed):
                candidates[candidate[1]] = (self.inputHistory.get(candidate[1], None))
            return candidates
        except:
            print "no candidates from markov process"
            return None

    
    ## Update the score dictionary with scores related to event significance.
    #
    #  @param self The object pointer.
    #  @param candidates <description of candidates>
    #  @param scoreDict <description of scoreDict>
    #  @return The score dictionary.
    #
    def getEventSignificanceScore(self, candidates, scoreDict):
        for index, event in candidates.iteritems():
            scoreDict[index] += event[self.eventListFormat.index('eventSignificance')] * self.eventSignificanceScore
        return scoreDict
    
    
    ## Update the score dictionary with scores related to index position, e.g. give score to the "first higher available index".
    #
    #  @param self The object pointer.
    #  @param candidates <description of candidates>
    #  @param scoreDict <description of scoreDict>
    #  @param prevIndex <description of prevIndex>
    #  @return The score dictionary.
    #
    def getIndexScore(self, candidates, scoreDict, prevIndex, voice, indexFollowScore):
        if indexFollowScore == 'None':
            indexFollowScore = self.indexFollowScore
        if voice == 1:
            indexFollowScore *= 2
        for index, event in candidates.iteritems():
            if index == prevIndex + 1:
                scoreDict[index] += indexFollowScore
        return scoreDict

    
    ## Update score dictionary with scores related to the specified pitch range of the melody.
    #
    #  @param self The object pointer.
    #  @param candidates <description of candidates>
    #  @param scoreDict <description of scoreDict>
    #  @param prevPitch <description of prevPitch>
    #  @param paramFunc <description of paramFunc>
    #  @return The score dictionary.
    #
    def getRangeScore(self, candidates, scoreDict, prevPitch, paramFunc, voiceRangeScore):
        if voiceRangeScore == 'None':
            voiceRangeScore = self.outOfRangeScore
        for index, event in candidates.iteritems():
            if paramFunc == self.markovPitch:
                newPitch = event[self.eventListFormat.index('pitch')]
            if paramFunc == self.markovInterval:
                newPitch = prevPitch + event[self.eventListFormat.index('interval')]
            
            # reset penalties
            rangePenaltyLo = 0
            rangePenaltyHi = 0
                    
            # test if the note is within any of the upper or lower gravity field,
            # essentially, if it is out of voice range
            fieldLo = newPitch - self.voiceRange[0]
            fieldHi = self.voiceRange[1] - newPitch
            # Calculate penalty based on how far into the field the note is
            if fieldLo < 0:
                rangePenaltyLo = (float(abs(fieldLo))/self.voiceRangeBorder)
            if fieldHi < 0:
                rangePenaltyHi = (float(abs(fieldHi))/self.voiceRangeBorder) 
            # update score
            scoreDict[index] += (rangePenaltyLo + rangePenaltyHi) * voiceRangeScore
        return scoreDict

    
    ## Check all candidates for the interval from other simultaneously sounding pitches.
    #  The score for each candidate is based on how the next note will relate harmonically to all other sounding notes.
    #
    #  @param self The object pointer.
    #  @param candidates <description of candidates>
    #  @param scoreDict <description of scoreDict>
    #  @param prevPitch <description of prevPitch>
    #  @param paramFunc <description of paramFunc>
    #  @return The score dictionary.
    #    
    def getHarmonicScore(self, candidates, scoreDict, prevPitch, paramFunc, voice):
        harmonicScore = self.harmonicScore
        if voice > 1:
            harmonicScore *= 2
        for index, event in candidates.iteritems():
            if paramFunc == self.markovPitch:
                newPitch = event[self.eventListFormat.index('pitch')]
            if paramFunc == self.markovInterval:
                newPitch = prevPitch + event[self.eventListFormat.index('interval')]

            voiceNum = 1
            harmonyScore = 0
            for pc in self.pitchClassesInUse:
                if pc == -1:   # if pitchclass not in use, skip
                    continue
                voiceNum += 1
                harmony = (newPitch - pc)%12
                ### look up interval*2 in self.harmonicIntervalScore to find score for this harmony
                harmonyScore += self.harmonicIntervalScore[harmony][1] 
            harmonyScore *= harmonicScore/float(voiceNum)
            scoreDict[index] += harmonyScore
        return scoreDict
       
    
    ## Randomly pick one from a dictionary of candidates.
    #  Return a tuple of (index, event), same as (key, value) in dictionary.
    #
    #  @param self The object pointer.
    #  @param candidates <description of candidates>
    #  @return A random candidate from the dictionary of candidates.
    #
    def pickOne(self, candidates):
        try:
            pick = random.randint(0, len(candidates) -1)
            return candidates.keys()[pick], candidates[candidates.keys()[pick]]             
        except:
            print 'markovMelody.pickOne : could not pick from candidates', candidates
            return None


    ## Get parameters for one event from (pitch based) markov process. Send event to csound.
    #  
    #  NB: HENTET FRA EVENTCALLER
    #
    #  @param self The object pointer.
    #  @param voice <description of voice>
    #  @param seed <description of seed>
    #  @param paramType <description of paramType>
    #  @param prevPitch <description of prevPitch>
    #  @param prevIndex <description of prevIndex>
    #  @param bpm <description of bpm>
    #  @return Delta time to timedEvents.
    #
    def playMarkovMel(self, voice, seed, paramType, prevPitch, prevIndex, bpm, voiceRangeScore='None', indexFollowScore='None', order='None', recursionLevel=0):
    
        #if recursionLevel > 0:
        #   print 'playMarkovMel recursively called', voice, seed, paramType, prevPitch, prevIndex, bpm, voiceRangeScore, order, recursionLevel
        if order == 'None':    
            order = self.markovOrder
        if order == 0:
            pool = 'all'
        else:
            pool = 'markov'
        originalSeed = seed
        seed = seed[-order:]
        #print '***seed***', seed
        if order <= 1:
            seed = seed[0]
        else:
            seed = tuple(seed)
        if paramType == 'pitch':
            paramFunc = self.markovPitch
        if paramType == 'interval':
            paramFunc = self.markovInterval
        try:
            index, event = self.selectOneEvent(voice, paramFunc, seed, prevIndex, prevPitch, pool, voiceRangeScore, indexFollowScore)
        except:
            print 'no event from markov melody, stopping voice %d' %voice
            self.setAutoNextEventMarkov(0, voice)
            return

        # if phrasePosition is to be used for expression control, this is the place to insert it
        phrasePosition = float(event[self.eventListFormat.index('phrasePosition')])
        phraseLength = float(event[self.eventListFormat.index('phraseLength')])
        # mapping formula for expression1
        # if the phrasePosition is at 2/3 of the full phraseLength it should be 1,
        # it is low at the start of a phrase, and tapers off after hitting max, as a standard musical wave gesture
        expression1 = (0.66 - abs(0.66 - (phrasePosition/phraseLength))) * 1.5

        instr = 1012
        interval = event[self.eventListFormat.index('interval')]
        #if recursionLevel > 0:
        #    print 'interval', interval
        if paramType == 'pitch':
            pitch = event[self.eventListFormat.index('pitch')]
            newSeed = pitch
        if paramType == 'interval':
            pitch = prevPitch + interval
            newSeed = interval
        #       print 'playMarkovMel', pitch
        velocity = event[self.eventListFormat.index('velocity')]
        delta = event[self.eventListFormat.index('delta')]
        duration = event[self.eventListFormat.index('duration')]
        voiceGroup = 6 + voice # voiceGroups 6,7,8


        # quick hack to keep durations consistent with original melody
        # works ok with midi imported files that have a quarter note reference for duration values
        duration *= (60.0/bpm)
#        duration *= 1.05 legato overlap modification

        ### output checking rules
        if pitch > self.voiceRange[1] or pitch < self.voiceRange[0]:
            voiceRangeScore = self.outOfRangeScore * 2
            indexFollowScore = self.indexFollowScore * 0.5
            #self.markovOrder = 0
            #print 'markov order set to 0 by output checking rules'
            newOrder = 0
            recursionLevel += 1
            if recursionLevel < 2:  
                #print 'playMarkovMel output rules triggered: order=', newOrder, 'recursionLevel', recursionLevel, 'interval', interval
                self.playMarkovMel(voice, originalSeed, paramType, prevPitch, prevIndex, bpm, voiceRangeScore, indexFollowScore, newOrder, recursionLevel)
            while pitch > self.voiceRange[1]:
                #print 'markov outout rules: pitch %i down one octave in voice %i' %(pitch, voice)
                pitch -= 12
            while pitch < self.voiceRange[0]:
                #print 'markov outout rules: pitch %i up one octave in voice %i' %(pitch, voice)
                pitch += 12

        pfields = [instr, 0, duration, voiceGroup, pitch, velocity, expression1]
        # update pitcClassesInUse for markovMel
        self.pitchClassesInUse[voice] = pitch%12

        # save new seed for next event function call (essentially this is "update markov history" for separate voices)
        if type(seed) == int or seed == None:
            nextSeed = [seed]
        else:
            nextSeed = list(seed) # convert from tuple to list
        nextSeed.append(newSeed)
        if len(nextSeed) > order:
            nextSeed.pop(0)

        return pfields, delta, nextSeed, pitch, index

    
    ## Returns the value of self.autoNextEventMarkov.
    #
    #  @param self The object pointer.
    #  @return The value of self.autoNextEventMarkov. 1 means markov process is running, 0 means markov processis not running.
    #
    def getAutoNextEventMarkov(self, voice=0):
        return self.autoNextEventMarkov[voice]
    
    
    ## Sets the value of self.autoNextEventMarkov
    #
    #  @param self The object pointer.
    #  @param autoNextEventMarkov The new value of self.autoNextEventMarkov
    def setAutoNextEventMarkov(self, autoNextEventMarkov, voice=0):
        self.autoNextEventMarkov[voice] = autoNextEventMarkov
        
        
    ## Import the song given by the name parameter.
    #
    #  @param self The object pointer.
    #  @param name The name of the song to be imported.
    #
    def importSong(self, name):
        self.eventListHandler.mergeEventsFromFile(name)

    
    ## Rewrites the event-significance for a song.
    #
    #  @param self The object pointer.
    #  @param songName The name of the song to be rewritten event-significance for.
    #  @param value The new value of the event-significance for given song.
    #
    def rewriteEventSignificanceInSong(self, songName, value):
        self.eventListHandler.rewriteEventSignificanceInSong(songName, value)
