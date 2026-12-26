#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file eventListHandler.py
## \brief Import songs into eventList from midi file.
## \author Øyvind Brandtsegg


from util.midiFileReader import *
import phraseAnalyze
import copy
import re


## Event list handler.
#
#  Import songs into eventList from midi file,
#  merge new events into eventList (realtime or file read events),
#  keep track of 'song markers' for each chunk of added events,
#  initiate analysis of event list,
#  keep track of eventList format as markers and analysis parameters are added.
#
class EventListHandler:

    markovMel = 'instance pointer for the Cross Correlation class'
    
    midiFileReader = 'instance of MIDI file reader class'

    ## Class constructor.
    #
    #  @param self The object pointer.
    #  @param eventListFormat <description of eventListFormat>
    #  @param markovMel An instance of the Markov melody class.
    #  @param eventList An event list (default=None).
    #
    def __init__(self, eventListFormat, markovMel, eventList=None):

        self.eventListFormat = eventListFormat

        self.markovMel = markovMel
        
        self.eventList = {}
        self.songlist = [] # format:[[songName, indexStart],[songName, indexStart]...]
        self.realtimeSection = 0
        self.realtimeIndex = 0

        self.phraseAnalysis = phraseAnalyze.PhraseAnalysis(self.eventListFormat)

        self.midiFileReader = MidiFileReader()


    ## Merge events from file.
    #
    #  Import a melody from file and append it's events to the excisting eventList.
    #  Append 'songMarker' and 'eventSignificance' parameters to the event.
    #
    #  @param self The object pointer.
    #  @param filename Name of file to import melody from
    #
    def mergeEventsFromFile(self, filename):

        # check if this song (or one with the same name) has already been imported
        songs =[]
        for item in self.songlist:
            songs.append(item[0])
        if filename in songs:
            print 'song already in eventList or duplicate song name, aborting import'
            return None

        # find the next available index
        try:
            startIndex = max(self.eventList.keys()) + 1
        except:
            # if eventList is empty
            startIndex = 0

        #default parameter values
        defaultPhrasePosition = 0
        defaultPhraseLength = 1
        defaultSignificance = 1.0

        # import and merge events    
        tempdict = self.midiFileReader.importMidiTextFile('midi/%s.txt' %filename)
        for index, event in tempdict.iteritems():
            if index == 0:
                marker = '%s_Start' %filename
                self.songlist.append([filename, startIndex])
            else:
                marker = index
            self.eventList.setdefault(index+startIndex, event).extend(
                [marker, defaultPhrasePosition, defaultPhraseLength, defaultSignificance])
            #print 'at index', index+startIndex, self.eventList[index+startIndex]
            self.analyzePitchInterval(index+startIndex)
            self.markovAnalyzeEvent(index+startIndex, event)
            self.phraseAnalysis.analyzeEvent(event, index+startIndex)
        #print 'self.songlist', self.songlist
        #print 'eventlist', self.eventList


    ## Merge event from realtime.
    #
    #  Append realtime event to eventList.
    #  Append 'songMarker' and 'eventSignificance' parameters to the event.
    #
    #  @param self The object pointer.
    #  @param event <description of event>
    #  @param sectionStart <description of sectionStart>
    #
    def mergeEventFromRealtime(self, event, sectionStart):

        # find the next available index
        try:
            startIndex = max(self.eventList.keys()) + 1
        except:
            # if eventList is empty
            startIndex = 0

        #default eventSignificance
        defaultSignificance = 1.0

        if sectionStart == 1:
            self.realtimeSection += 1
            marker = '%s%i_Start' %('realtimeSection', self.realtimeSection)
            self.realtimeIndex = 0
            name =  '%s%i' %('realtimeSection', self.realtimeSection)
            self.songlist.append([name, startIndex])
        else:
            self.realtimeIndex += 1
            marker = self.realtimeIndex
        self.eventList.setdefault(startIndex, event).extend(
            [marker, defaultPhrasePosition, defaultPhraseLength, defaultSignificance])
        self.analyzePitchInterval(index+startIndex)
        self.markovAnalyzeEvent(index+startIndex, event)
        self.phraseAnalysis.analyzeEvent(event, index+startIndex)


    ## Analyze pitch interval
    #
    #  Analyze the melodic interval from the previous event to this event,
    #  write the interval as a parameter to the event in the eventList.
    #
    #  @param self The object pointer.
    #  @param index <description of index>
    #
    def analyzePitchInterval(self, index):

        currentPitch = self.eventList[index][self.eventListFormat.index('pitch')]
        try:
            prevPitch = self.eventList[index-1][self.eventListFormat.index('pitch')]
        except:
            prevPitch = currentPitch #interval is zero if no previous event is found
        if type(self.eventList[index][self.eventListFormat.index('songMarker')]) == str:
            prevPitch = currentPitch # if this event is the first of a song/section, interval should be zero
        interval = currentPitch - prevPitch
        self.eventList[index].insert(self.eventListFormat.index('interval'), interval) # insert the interval into the parameter list for the event


    ## Analyze Markov event
    #
    #  Include the event in the markov STM.
    #
    #  @param self The object pointer.
    #  @param index <description of index>
    #  @param event Event to be analyzed.
    #
    def markovAnalyzeEvent(self, index, event):

        self.markovMel.markovPitch.analyze(event[self.eventListFormat.index('pitch')], index)
        self.markovMel.markovInterval.analyze(event[self.eventListFormat.index('interval')], index)
        self.markovMel.inputHistory[index] = event


    ## Change significance of an event.
    #
    #  Rewrite the value representing an event's eventSignificance.
    #
    #  @param self The object pointer.
    #  @param fromIndex Rewrite significance from this index...
    #  @param toIndex ... to this index.
    #  @param value New significance value
    #
    def rewriteEventSignificance(self, fromIndex, toIndex, value):

        for index in range(fromIndex, toIndex+1):
            self.eventList[index][self.eventListFormat.index('eventSignificance')] = value 


    ## Change significance of all events in a song.
    #
    #  Rewrite the value representing eventSignificance for all events in a song.
    #
    #  @param self The object pointer.
    #  @param songName Name of song to adjust.
    #  @param value New significance value
    #
    def rewriteEventSignificanceInSong(self, songName, value):

        try:
            fromIndex, toIndex = self.findSongIndex(songName)
        except:
            print 'event significance not modified'
            return
        self.rewriteEventSignificance(fromIndex, toIndex, value)
        print 'song %s events now has event significance of %f' %(songName, value)


    ## Find the start and end index for a song in the eventList.
    #
    #  @param self The object pointer.
    #  @param songName Name of song to find indices for.
    #  @return The start and end index for a song in the eventList.
    #
    def findSongIndex(self, songName):

        markerName = '%s_Start' %songName
        songMarker = self.eventListFormat.index('songMarker')
        startIndex = None
        endIndex = 0
        # find start index
        for index,event in self.eventList.iteritems():
            if event[songMarker] == markerName:
                startIndex = index
                break
        if startIndex == None:
            print 'findSongIndex: song not found in eventList', songName
            return None
        index = startIndex
        # find end index
        while endIndex == 0:
            index += 1
            # if it's the very last event in the eventList,
            if index == len(self.eventList):
                endIndex = index-1
                break
            # if it's not an int, it is the start marker of the next song,
            # in both cases, we're at the last event of this song
            if type(self.eventList[index][songMarker]) != int:
                endIndex = index-1
                break
        return startIndex, endIndex







def test():
    '''
    a basic test to be run if the module is run as main
    '''
    mergeEventFromRealtime([1, 69, 84, 1.0, 1.0], 1)
    mergeEventFromRealtime([1, 68, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 67, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 66, 84, 1.0, 1.0], 0)
    mergeEventsFromFile('RAINBOW')
    mergeEventFromRealtime([1, 69, 84, 1.0, 1.0], 1)
    mergeEventFromRealtime([1, 68, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 67, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 66, 84, 1.0, 1.0], 0)
    mergeEventsFromFile('PRINCE')
    mergeEventFromRealtime([1, 69, 84, 1.0, 1.0], 1)
    mergeEventFromRealtime([1, 68, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 67, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 66, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 59, 84, 1.0, 1.0], 1)
    mergeEventFromRealtime([1, 58, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 57, 84, 1.0, 1.0], 0)
    mergeEventFromRealtime([1, 56, 84, 1.0, 1.0], 0)
    for index, event in self.eventList.iteritems():
        print index, event

if __name__ == '__main__':
    test()
