#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file intervalMelody.py
## \brief An interval melody generator.
## \author Øyvind Brandtsegg


import copy
import random
from util.listOperations import *


## An interval melody generator.
#
#  This is a melody generator.
#  It takes a list of intervals and generates a melody
#  by adding the interval to a "currentNote".
#  If the melody range exceeds high or low limits for the range,
#  the selected interval is inverted as this may help getting the melody back in range
#  (aditional measures for range control should be implemented)
#  It also has some rules for harmony when more than one voice plays simultaneously.
#  The rules takes into account already sounding notes in other voices,
#  and uses a set of "preferred harmony intervals", which is in essence a weighted list of all intervals within an octave.
#  The melodic interval series is also weighted, so that there is a bias towards playing the interval series as is,
#  and if that is not possible, try to invert or reverse the series.
#  The harmony interval score and the melody interval score are summed,
#  and the candidate with the highest score is used as the next note.
#
class IntervalMelody:

    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        self.intervalSeries = [1,4,-1,-2] # melodic interval series
        self.hiLimit = 84
        self.lowLimit = 48
        self.rhythmIntensity = 0.85
        self.rhythms = [
                        [[4,4,127],[2,2,80],[2,2,90],[2,2,90],[3,3,110],[8,6,100]],
                        [[4,4,127],[1,1,75], [3,3,80],[2,2,90],[3,3,107],[8,7,100]],
                        [[2,2,110],[2,2,80],[1,1,100],[3,3,100],[4,3,90]],
                        [[2,2,127],[2,2,105],[2,2,115],[1,1,98],[1,1,105],[1,1,110],[1,1,115],[2,2,90],[2,2,80],[2,2,90],[4,3,90]],
                        [[1,1,127],[1,1,120],[0.5,0.5,110],[3.5,3,127],[6,4,90]],
                        [[1,1,127],[1,1,127],[0.5,0.5,70],[0.5,0.5,80],[1,1,90],[1,1,95],[1,1,110],[1,1,127]],
                        [[0.5,0.5,127],[0.5,0.5,95],[1,1,90],[2,1,80],[4,3,95]],
                        [[0.5,0.5,127],[0.5,0.5,65],[0.5,0.5,75],[0.5,0.5,80],[0.5,0.5,85],[0.5,0.5,90],[0.5,0.5,95],[0.5,0.5,100],[1,1,110],[3,2,80]],
                        [[0.25,0.25,127],[0.75,0.7,80],[4,3,80]],
                        [[0.25,0.25,127],[0.25,0.25,80],[0.5,0.3,70],[0.5,0.5,100],[0.25,0.25,90],[0.25,0.25,80],[4,3,75]],
                        [[0.125,0.125,100],[0.125,0.125,90],[0.75,0.75,105],[4,3,85]]
                       ]
        # original ruleChorale Rhythms                
        #self.rhythms =  [
        #                [[1,1,127],[1,1,127],[0.5,0.5,127],[3.5,3.0,127]],
        #                [[0.5,0.5,127],[0.5,0.5,127],[1,1,127],[4,2,127]],
        #                [[1,1,127],[1,1,80],[1,1,80],[1,1,80],[1,1,90],[1,1,90],[1,1,95],[1,1,100],[1,1,105],[1,1,110],[2,2,115],[4,2,100]]
        #                ]        
 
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
        self.harmonicScoreWeight = 1.5    # how much emphasis is placed on harmonic relations in comparision to melodic relation (firmness of melodic interval series)

        self.seriesNormalScore = 4.0  # score for following the series in normal order
        self.seriesInverseScore = 3.0 # score for inverting the intervals in the series
        self.seriesReverseScore = 2.0 # score for reversing the intervals in the series
        self.seriesRevInvScore = 1.0  # score for reversing and inverting the intervals in the series
        self.changeMutationScore = -1.0 # penalty for changing the mutation, e.g. from normal to inverse or vice versa
            

    ## Generate pitch and delta time for the next note in the melody.
    #
    #  @param self The object pointer.
    #  @param voice <description of voice>
    #  @param basePitch <description of basePitch>
    #  @param intervalSeries <description of intervalSeries>
    #  @return Pitch, series and delta.
    #
    def nextNote(self, voice, basePitch, mutationType='normalMutation', seriesIndex=-1, remainingRhythm=[]):
        
        # get the interval series
        intervalSeries = copy.copy(self.intervalSeries)

        # rotate the interval series one more step than the previous seriesIndex
        seriesIndex = (seriesIndex+1)%len(intervalSeries)
        listRotate(intervalSeries, seriesIndex)

        # generate all melodic valid candidates, with score.
        # this is a list of size 4*2 (interval, score)
        melodicCandidates = self.generateIntervalCandidates(intervalSeries, mutationType)
        # generate all harmonic valid candidates, with score.
        # this is a list of size 12*2 (interval, score)
        harmonicCandidates = self.generateHarmonicCandidates(basePitch, voice)
        # for tuning scores
        #print 'melodic', melodicCandidates, 'harmonic', harmonicCandidates

        # sum scores and select (sum those intervals that is found in both lists, leave others untouched)
        scoreList = []
        for hCandidate in harmonicCandidates:
            for mCandidate in melodicCandidates:
                if hCandidate[0] == mCandidate[0]:
                    hCandidate[1] += mCandidate[1]
            scoreList.append(hCandidate[1])
        # select the one with highest score, collect into list if more than one with equal score
        highScore = max(scoreList)
        selectCandidates = []
        for hCandidate in harmonicCandidates:
            if hCandidate[1] == highScore:
                selectCandidates.append(hCandidate)
        # print 'number of equal candidates ', len(selectCandidates), selectCandidates, harmonicCandidates
        selectCandidate = selectCandidates[0][0] # pick the first one, and leave only the interval (discard score)
            
        pitch = basePitch + selectCandidate
        #print 'pitch', pitch, basePitch
        # range control
        invertedFlag = 1
        if pitch > self.hiLimit and selectCandidate > 0:
            pitch = basePitch - selectCandidate
            invertedFlag = -1
        if pitch < self.lowLimit and selectCandidate < 0:
            pitch = basePitch - selectCandidate
            invertedFlag = -1
        #print 'after range pitch', pitch, basePitch
        
        # check what mutation of the intervalSeries the selected interval can be found in
        # return the mutationType used, so that the voice will try to continue on the last used mutation of the series
        selectCandidate *= invertedFlag
        if selectCandidate == melodicCandidates[0][0]:
            #if mutationType != 'normalMutation':
                #print 'mutationType Changed to Normal'
            mutationType = 'normalMutation'
        elif selectCandidate == melodicCandidates[1][0]:
            #if mutationType != 'reverseMutation':
                #print 'mutationType Changed to Reverse'
            mutationType = 'reverseMutation'
        elif selectCandidate == melodicCandidates[2][0]:
            #if mutationType != 'inverseMutation':
                #print 'mutationType Changed to Inverse'
            mutationType = 'inverseMutation'
        elif selectCandidate == melodicCandidates[3][0]:
            #if mutationType != 'revinvMutation':
                #print 'mutationType Changed to RevInv'
            mutationType = 'revinvMutation'
        else:
            print '%d does not belong in interval series'%selectCandidate, ', voice', voice, 'will use %s for next note'%mutationType
        
        delta, duration, velocity, phraseEndFlag, remainingRhythm =  self.generateRhythm(remainingRhythm)
        # print 'ruleChorale', voice, remainingRhythm
        # update pitchclasses in use
        self.pitchClassesInUse[voice] = pitch%12
        return (pitch, mutationType, seriesIndex, delta, duration, velocity, phraseEndFlag, remainingRhythm)
        

    ## Generate the next pitch based on the interval series.
    #
    #  @param self The object pointer.
    #  @param basePitch <description of basePitch>
    #  @param intervalSeries <description of intervalSeries>
    #  @return The next pitch based on the interval series.
    #
    def generatePitch(self, basePitch, intervalSeries):

        interval = intervalSeries.pop(0)
        if (basePitch + interval > self.hiLimit or
            basePitch + interval < self.lowLimit):
            #print 'inverse series'
            intervalSeries = self.invertIntervals(intervalSeries)
        return [basePitch + interval, intervalSeries]


    ## Generate intervalCandidates based on the interval series,  give each interval a score
    #
    #  @param self The object pointer.
    #  @param intervalSeries <description of intervalSeries>
    #  @param mutationType <description of mutationType>
    #  @return The list of candidates generated.
    #
    def generateIntervalCandidates(self, intervalSeries, mutationType):
        
        # Sum the mutation type scores with the (negative) score for changing mutation.
        # As the input argument mutationType refers to the previous mutation type used,
        # the self.changeMutationScore affects the tendency to stick to the same mutationType
        # as the previous note in the series had used.
        normalScore = self.seriesNormalScore
        reverseScore = self.seriesReverseScore
        inverseScore = self.seriesInverseScore
        revinvScore = self.seriesRevInvScore
        if mutationType == 'normalMutation':
            normalScore -=  self.changeMutationScore
        if mutationType == 'reverseMutation':
            reverseScore -=  self.changeMutationScore
        if mutationType == 'inverseMutation':
            inverseScore -=  self.changeMutationScore
        if mutationType == 'revinvMutation':
            revinvScore -=  self.changeMutationScore        
        
        iNormal = intervalSeries[0] # normal
        iReverse = intervalSeries[-1] # reverse
        iInverse = - iNormal # inverse    
        iRevInv = - iReverse # reverse and inverse
        intervalCandidates = [[iNormal, normalScore],
                              [iReverse, reverseScore],
                              [iInverse, inverseScore],
                              [iRevInv, revinvScore]]
        return intervalCandidates


    ## Generate candidates for the interval from the current note (basePitch)
    #  to other simultaneous pitches. All possible intervals within an octave range are returned
    #  with a score based on how the next note will relate harmonically to all other sounding notes
    #
    #  @param self The object pointer.
    #  @param basePitch <description of base pitch>
    #  @param voice <description of voice>
    #  @return Harmonic score list.
    #
    def generateHarmonicCandidates(self, basePitch, voice):
        '''
        Generate candidates for the interval from the current note (basePitch)
        to other simultaneous pitches. All possible intervals within an octave range are returned
        with a score based on how the next note will relate harmonically to all other sounding notes
        '''
        voiceNum = 0
        # list to keep track of the score for each interval
        harmonyScoreList = [
            [-12,0],[-11,0],[-10,0],[-9,0],[-8,0],[-7,0],[-6,0],[-5,0],[-4,0],[-3,0],[-2,0],[-1,0],
            [0,0],[1,0],[2,0],[3,0],[4,0],[5,0],[6,0],[7,0],[8,0],[9,0],[10,0],[11,0], [12,0]]
        for pc in self.pitchClassesInUse:
            if pc == -1:   # if pitchclass not in use, skip
                continue
            #if voice == voiceNum:   # dont't check interval from itself
            #    continue
            voiceNum += 1
            for interval in range(-12,13):
                harmony = ((basePitch+interval) - pc)%12
                ### look up interval*2 in self.harmonicIntervalScore to find score for this harmony
                harmonyScore = self.harmonicIntervalScore[harmony][1] 
                ###write interval and score to new list and return this list
                harmonyScoreList[interval][1] += harmonyScore
        # divide by number of voices processed, and scale by self.harmonicScoreWeight
        for item in harmonyScoreList:
            item[1] *= self.harmonicScoreWeight/float(voiceNum+1)
        return harmonyScoreList


    ## Very simple rhythm generator. Takes a list of delta time factors,
    #  choose one randomly and remove it from the list
    #
    #  @param self The object pointer.
    #  @return Delta and duration time factor, phraseEnd flag
    #
    def generateRhythm(self, remainingRhythm):
        phraseEndFlag = 0
        if remainingRhythm == []:
            select = (random.random()*0.3)+(self.rhythmIntensity*0.85)
            if select > 1.0:
                select = 1.0            
            select = int(select*(len(self.rhythms)-1))
            remainingRhythm = copy.copy(self.rhythms[select])
            #print 'ruleChorale rhythm:', self.rhythmIntensity, select, remainingRhythm
        delta, duration, velocity = remainingRhythm.pop(0)
        if len(remainingRhythm) == 0:
                phraseEndFlag = 1
                delta += int(2-self.rhythmIntensity)*(random.random()*2) # add a slight pause after rhythmic phrase end
        return delta, duration, velocity, phraseEndFlag, remainingRhythm

    
    ## Melodic interval inversion, +1 becomes -1 and so on
    #
    #  @param self The object pointer.
    #  @param alist The interval list to invert.
    #  @return The inverted interval list.
    #
    def invertIntervals(self, alist):

        for i in range(0, len(alist)):
            alist[i] = - alist[i]
        return alist
        
        
    ## Gets the melodic interval series.
    #
    # @param self The object pointer.
    # @return The melodic interval series.
    #
    def getIntervalSeries(self):
        return self.intervalSeries
        
    
    ## Sets the melodic interval series.
    #
    # @param self The object pointer.
    # @param intervallist The melodic interval series.
    #
    def setIntervalSeries(self, intervallist):
        self.intervalSeries = [] # clear list, as new list might have different length
        for item in intervallist:
            self.intervalSeries.append(item)
        #print 'current interval series : ', self.intervalSeries

    
    ## Sets the voice range of the melodic interval series.
    #
    # @param self The object pointer.
    # @param voiceRangeList An array of 2 where first element is start and second is the end of the voice range.
    #
    def setVoiceRange(self, voiceRangeList):
        self.loLimit = voiceRangeList[0]
        self.hiLimit = voiceRangeList[1]
        
    
    ## Set the scores for each (of the 11) harmonic intervals.
    #  Input is a list of scores, outputs a list of lists [[interval, score], [i,s]...]
    #
    # @param self The object pointer.
    # @param scoreList A list of the harmonic interval score.
    #
    def setHarmonicIntervalSet(self, scoreList):
        if len(scoreList) < 11:
            print 'warning: you did specify score for only %i out of 11 intervals' %len(scoreList)
        index = 0
        for item in scoreList:
            self.harmonicIntervalScore[index] = [index,item]
            index += 1
        print 'current harmonicIntervalScore : ', self.harmonicIntervalScore

    
    ## Set the harmonic score for the rule chorale melody generator, tilting the bias towards regarding harmony more importent than melody (intervals).
    #
    # @param self The object pointer.
    # @param weight <description of weight>
    #
    def setHarmonicScoreWeight(self, weight):
        self.harmonicScoreWeight = weight
        
    
    ## Set the scores for the normal, reversed, inverted and reverseinverted series mutations.
    #  The input is a list, outputs to 4 separate variables in ruleChorale.
    #
    # @param self The object pointer.
    # @param mutationScoreList This input is a list, outputs to 4 separate variables in ruleChorale.
    #
    def setMutationTypeScore(self, mutationScoreList):
        self.seriesNormalScore = mutationScoreList[0]
        self.seriesReverseScore = mutationScoreList[1]
        self.seriesInverseScore = mutationScoreList[2]
        self.seriesRevInvScore = mutationScoreList[3]
        
    
    ## Sets the score (normally negative) for changing mutation type in ruleChorale.
    # 
    # @param self The object pointer.
    # @param mutationType <description of mutationType>
    #
    def changeMutationType(self, mutationType):
        self.changeMutationScore = mutationType
                
        
