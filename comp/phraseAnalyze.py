#!/usr/bin/python
# -*- coding: latin-1 -*-

##\file phraseAnalyze.py
##\brief Analysis module for eventlist. Divide an eventlist into phrases, based on analysis rules
##\author Øyvind Brandtsegg

## This class holds analysis functions to divide an eventlist into phrases.
#  The output is appended to each event in the (input) event list.
#  Output is (for each event) "phrase position" and "phrase length".
#  Phrase position refers to an events position in a phrase.
#
#  The analysis rules may be weighted, as each rule applied gives a score to each event,
#  and the events with the highest score is considered to be an "end of phrase" event.
#  Analysis rules:
#  
#  * start time:
#  1. if currentDelta time >= previousDelta, we might have a phrase end (+  points)
#  - averageDelta is calculated over the previous 4 events
#  2. if currentDelta time >= averageDelta, we might have a phrase end (+ points)
#  3. if currentDelta time <= nextDelta, we probably do *not* have a phrase end (- points)
#  * duration
#  4 if currentDuration < currentDelta, we might have a phrase end, but it might also just be staccato playing,
#     Let's use a function of (duration/currentDelta), limited upwards to 4,
#     and if it is less than 1, result in a negative score limited downwards to minus 4
#  * velocity
#  5. assume that a new phrase starts with an accent:
#     if currentVelocity > averageVelocity, the *previous* event might be a phrase end event (+ 2 points)
#  * selection rules
#  S1. if the score for an event is highest of the 4 last events, consider it a potential phraseEnd event
#  S2. if the score for a potential event is lower than the average(*factor) of the 4 last potential events,
#      do not consider it a potential event anymore.
#      The threshold factor might be adjusted down when a potential event is discarded,
#      to accomodate adaption to changes in the musical material to be analyzed.
#      If the threshold factor is adjusted, it might also need to be reset (upwards adjusted) when an event is not discarded.
#
class PhraseAnalysis:


    ## The constructor.
    #
    #  @param self The object pointer.
    #  @param eventListFormat <description of eventListFormat>
    #  @param eventlist <description of eventlist>. Default = None.
    #    
    def __init__(self, eventListFormat, eventlist=None):
    
        self.eventListFormat = eventListFormat
    
        self.eventlist = {}
        self.scoreEventlist = {}
        self.scoreEventlistPos = {}
#        self.outputEventlist = {}
#        self.inputeventListFormat = ['channel', 'pitch', 'velocity', 'delta', 'duration']
        self.eventListFormat = eventListFormat #['channel', 'pitch', 'velocity', 'delta', 'duration', 'phrasePosition', 'phraseLength']
        self.phraseEndCandidates =[] # list for holding potential candidates for phrase end events
        self.phraseEndCandidatesFiltered =[] # filtered list of candidates

        # variables, parameters
        self.currentDelta = 0
        self.currentDuration = 0
        self.previousDelta = 0
        self.averageDelta = 0
        self.averageNumEvents = 5 # number of events to average delta times over
        self.phraseLength = 0
        self.phrasePosition = 0

        # rules parameters
        self.minLength = 2
        self.normalLength = 12
        self.maxLength = 24
        # rules scores, listed in the same order as the rules above
#        self.normalPhraseLengthScore = 2.0
#        self.tooLongPhraseScore = - 5.0
#        self.tooShortPhraseScore = - 5.0

        self.deltaToPreviousScore = 1.0
        self.deltaToNextScore = - 1.0
        self.deltaToAverageScore = 4.0
        self.durationToDeltaLimit = 4 # rule 9 limit (positive and negative)
        self.durationToDeltaScale = 3.0 # rule 9 scale factor (equal points given if duration = (0.5*delta)
        self.velocityToAverageScore = 1.0
        self.endCandidatesFilterFactor = 1.3    # factor for adjusting the threshold for filtering end of phrase candidates 
        
        # analyze eventlist if present as argument
        if eventlist:
            for index,event in eventlist.iteritems():
                self.analyzeEvent(event, index)
                
    
    ## Analyze events from the event list or realtime input, one by one.
    #  Give each event a score, as candidate for a "phrase end" event (the last event in a phrase).
    #  Call cleanupParameters, which returns phrasePosition and phraseLength for each event.
    #  Append phrasePosition and phraseLength to the event's parameters in the event list,
    #  and add the event to self.outputEventlist
    #
    #  @param self The object pointer.
    #  @param event The event to be analyzed..
    #  @param index <description of index>
    #
    def analyzeEvent(self, event, index):
    
        self.eventlist[index] = event

        starttimeScore, prevDeltaScoreAdjust = self.checkStartTime(self.eventlist[index], index)
        durationScore =  self.checkDuration(event, index)
        velocityScore = self.checkVelocity(event, index)

        # store scores
        self.scoreEventlist[index] = [starttimeScore, durationScore, velocityScore]

        # adjust previous starttime score (rule 3)
        if prevDeltaScoreAdjust != 0:
            try:
                self.scoreEventlist[index-1][0] = self.scoreEventlist[index-1][0] + prevDeltaScoreAdjust
            except:
                pass

        # find phrase end candidates, and filter
        try:
            if self.preliminaryPhraseEndCandidates(index) == True:
                self.phraseEndCandidates.append(index)
                self.filterPhraseEndCandidates(index)
        except:
            pass

        # find phrasePosition and phraseLength for event,
        # append these parameters to event in eventlist
        self.phraseEventNumbering(index)
        
    
    ## A simple way of guessing phrase end positions, to be filtered later.
    #  Returns True for events considered candidates as "end of phrase events".
    #
    #  @param self The object pointer.
    #  @param index <description of index>
    #
    def preliminaryPhraseEndCandidates(self, index):
        # find highest score of 4 last events
        # if this one is highest, return true
        numEvents = 4
        score = sum(self.scoreEventlist[index])
        lastScores = []
        for i in range(index-numEvents, index):
            try:
                lastScores.append(sum(self.scoreEventlist[i]))
            except:
                pass
        try:
            return score > max(lastScores)        
        except:
            return False

    
    ## Select only the candidates with a good score.
    #  The definition of "a good score" is:
    #  score > (averageScore*thresholdFactor)
    #  The threshold factor might be (automatically) adjusted,
    #  to adapt for changes in the musical material being analyzed.
    #
    #  @param self The object pointer.
    #  @param index <desctiption of index>
    #
    def filterPhraseEndCandidates(self, index):
        # find average
        averageScore = 0
        numEvents = 4
        indexList = self.phraseEndCandidates[-numEvents:]
        numAverage = 0
        for eventIndex in indexList:
            averageScore += sum(self.scoreEventlist[eventIndex])
            numAverage += 1
        averageScore /= numAverage
        # check if this event's score is above threshold
        threshold = averageScore * self.endCandidatesFilterFactor
        score = sum(self.scoreEventlist[index])
#        print 'filter', indexList, averageScore, score
        if score > threshold:
            self.phraseEndCandidatesFiltered.append(index)
#        print 'phraseEndCandidatesFiltered', self.phraseEndCandidatesFiltered

    
    ## After phrase end positions have been determined,
    #  get phrasePosition and phraseLength for event,
    #  append these as parameters to the event in the eventlist.
    #  If phrase length has changes (as it will do incrementally when analyzing),
    #  rewrite the phraseLength parameter for all previous events in this phrase.
    #
    #  @param self The object pointer.
    #  @param index <description of index>
    #
    def phraseEventNumbering(self, index):
        if self.phraseEndCandidatesFiltered == []:
            if index not in self.eventlist.keys():
                return
            lastPhraseEnd = 0
        else:
            lastPhraseEnd = self.phraseEndCandidatesFiltered[-1]
        phrasePosition = 1
        phraseLength = (index - lastPhraseEnd) + 1
        for i in range(lastPhraseEnd, index+1):
            try:
                self.eventlist[i][self.eventListFormat.index('phrasePosition')] = phrasePosition
                self.eventlist[i][self.eventListFormat.index('phraseLength')] = phraseLength
            except:
                self.eventlist[i].append(phrasePosition)
                self.eventlist[i].append(phraseLength)
            phrasePosition += 1

    
    ## Check the delta time for this event against the delta time for the previous event,
    #  and against the average delta time for the few last events.
    #  Using the rules 4,5,6,7 and 8, give each event a score
    #
    #  @param self The object pointer.
    #  @param event The event to be checked start time for.
    #  @param index <description of index>
    #  @return <description of return>
    #
    def checkStartTime(self, event, index):
        averageDelta = self.findAverage(event, index, 'delta')
        currentDelta = event[self.eventListFormat.index('delta')]
        try:
            previousDelta = self.eventlist[index-1][self.eventListFormat.index('delta')]
        except:
            previousDelta = currentDelta
        score = 0
        prevScoreAdjust = 0

        # rule 1
        score += (currentDelta/previousDelta)*self.deltaToPreviousScore
        # rule 2
        score += (currentDelta/averageDelta)*self.deltaToAverageScore

        # rule 3
        # lookahead to next event, but delayed by one event to enable realtime input
        if previousDelta <= currentDelta:
            prevScoreAdjust += self.deltaToNextScore
        
        return score, prevScoreAdjust
        
    
    ## Finds the average parameter value over the last few events.
    #  Number of events to average over defaults to 4, but is accessible via self.averageNumEvents.
    #  At the beginning of the event list, there's no previous history of events, so fewer than specified events is used at the start of eventlist.
    #
    #  @param self The object pointer.
    #  @param event The event to be found average on.
    #  @param index <description of index>
    #  @param parameter <description of parameter>. Default = 'delta'
    #  @return The average parameter value over the last few events.
    #
    def findAverage(self, event, index, parameter='delta'):
        average = 0
        for i in range(index-self.averageNumEvents, index):
            try:
                event_i = self.eventlist[i]
            except:
                event_i = event
            average += event_i[self.eventListFormat.index(parameter)]
        average /= float(self.averageNumEvents)
        return average

    
    ## Check the duration of this event against the delta time.
    #  Using rule 4, give each event a score
    #
    #  @param self The object pointer.
    #  @param event The event to be checked duration on.
    #  @param index <description of index>
    #  @return The score of the event.
    #
    def checkDuration(self, event, index):
        duration = event[self.eventListFormat.index('duration')]
        delta = event[self.eventListFormat.index('delta')]
        score = duration/delta 
        if score > self.durationToDeltaLimit:
            score = self.durationToDeltaLimit
        # for duration/delta relationship less than one, give a negative score
        if score < 1.0:
            score = - 1.0 / score
            if score < - self.durationToDeltaLimit:
                score = - self.durationToDeltaLimit
        # transpose score by 1.0 closer to zero,
        # make it zero instead of 1.0 when duration and delta equal
        if score >= 0.0:
            score -= 1.0
        else:
            score += 1.0

        # invert and scale score
        score *= - self.durationToDeltaScale
        return score

    
    ## Check if the current event has a velocity accent (rule 5)
    #
    #  @param self The object pointer.
    #  @param event The event to be checked velocity on.
    #  @param index <description of index>
    #  @return The score of the event.
    #
    def checkVelocity(self, event, index):
        averageVelocity = self.findAverage(event, index, 'velocity')
        currentVelocity = event[self.eventListFormat.index('velocity')]
        score = (currentVelocity/averageVelocity)*self.velocityToAverageScore
        return score

