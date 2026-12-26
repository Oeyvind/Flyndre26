#!/usr/bin/python
# -*- coding: latin-1 -*-

##\file midiControl.py
##\brief A class that handles midi input.
##\author Øyvind Brandtsegg


import copy


## A class that handles midi input.
class MidiControl:


    # globals related to routing of midi when recording
    recordEnableRuleChoraleIntervalSeries = 0
    previousNoteNum = 0
    intervalSeriesClearFlag = 0
    
    # Other class variables
    eventCaller = "instance of EventCaller class"
    
    
    ## The constructor.
    #
    # @param self The object pointer.
    # @param eventCaller The eventCaller object to where midi-inputs are passed.
    #
    def __init__(self, eventCaller):
        self.eventCaller = eventCaller
        self.eventCaller.setMidiControl(self)
    
    
    ## Receives realtime midi note on data from csound.
    #
    # @param self The object pointer.
    # @param noteNum <description of noteNum>
    # @param velocity <description of velocity>
    #
    def midiNoteInput(self, noteNum, velocity):
        print 'csound midi note input:', noteNum, velocity
        if self.recordEnableRuleChoraleIntervalSeries == 1:
            print 'jepp'
            self.updateRuleChoraleIntervalSeries(noteNum)
        else:
            print 'nah'


    ## Receives realtime midi note off data from csound.
    #
    # @param self The object pointer.
    # @param noteNum <description of noteNum>
    #
    def midiNoteInputOff(self, noteNum):
        print 'csound midi note off:', noteNum
        pass


    ## Update the interval series with intervals derived from realtime midi input.
    #
    # @param self The object pointer.
    # @param noteNum <description of noteNum>
    #
    def updateRuleChoraleIntervalSeries(self, noteNum):
        # get the current interval series
        intervalSeries = self.eventCaller.getChoraleIntervalSeries()
        # convert noteNum to int for better display
        noteNum = int(noteNum)
        if self.previousNoteNum == 0: # the first note input only sets previousNoteNum and returns, setting up to measure first interval
            self.previousNoteNum = noteNum
            self.intervalSeriesClearFlag = 1
            return
        if self.intervalSeriesClearFlag == 1:
            intervalSeries = []
            self.intervalSeriesClearFlag = 0
        interval = noteNum - self.previousNoteNum
        self.previousNoteNum = noteNum
        intervalSeries.append(interval)
        intervalSeriesString = ""
        for item in intervalSeries:
            if type(item) == int:
                item = str(item)
                intervalSeriesString += item
                intervalSeriesString += ", " #comma and whitespace
        # slice off last comma and whitespace
        intervalSeriesString = intervalSeriesString[:-2]
        print 'interval series', intervalSeriesString
        self.eventCaller.updateRuleChoraleIntervalSeriesGUI(intervalSeriesString)    #TODO: Kanskje en bedre måte å gjøre dette på..
        self.eventCaller.setChoraleIntervalSeries(intervalSeries)
        

    ## Enable/Disable midi recording of interval series, clearing any previous interval series when recording new intervals.
    #
    # @param self The object pointer.
    # @param enabled Whether midi recording of interval series should be enabled (1) or disabled (0)
    # @param previousNoteNum The previous note number.
    #    
    def setChoraleIntervalSeriesRecordEnable(self, enabled, previousNoteNum):
        self.recordEnableRuleChoraleIntervalSeries = enabled
        self.previousNoteNum = previousNoteNum
        