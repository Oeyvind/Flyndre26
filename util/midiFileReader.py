#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file midiFileReader.py
## \brief Reads a MIDI song from a text file


import re
import sys
import math


## MIDI text file melody reader
#
#  Oeyvind Brandtsegg 2005 - obrandts@online.no
#  
#  Read a midi text file (created with mf2t.exe),
#  isolate note events,
#  write these events to a dictionary in the following format:
#  {index: [instrument, pitch, velocity, delta, duration]}
#  
#  Observe:
#  The midi file must contain a monophonic melody, with no note overlaps !
#  
#  The time parameters (delta and duration) are written in a simple "multiplier" format,
#  where 1.00 equals a quarter note, 2.00 equals a half note, 0.5 equals an 8th note and so on.
#  The resulting dictionary is exported as a text file with the extension .mel
#  
#  The index parameter is supplied incrementally for each event when processed in this module.
#  
#  The first part of the filename is used as an argument
#  when calling this function from the command line
#  (e.g. midifileRead.py testmelody)
#  
#  example:
#  midifileRead.py testmelody
#  will try to read a file called 'testmelody.txt',
#  and write output data to a file called 'testmelody.mel'
#  
class MidiFileReader:

    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):

        # pattern for finding the word "On" in a line
        # this is used to filter out lines that does not contain note data
        self.getNoteLine = re.compile('On')

        # pattern for finding the delta time (number at start of a line)
        self.getDelta = re.compile('(\A\d*)')

        # pattern for finding the midi note number in a line
        self.getNoteNum = re.compile('((?<=n\=)\d*)')

        # pattern for finding the midi note velocity in a line
        self.getNoteVel = re.compile('((?<=v\=)\d*)')

        # pattern for finding the midi channel in a line
        self.getNoteCh = re.compile('((?<=ch\=)\d*)')

        # pattern for finding the rest of the line where the parameters are
        # this looks for any number after ':', or after space or tab
        # --- NOTE: replaced hard-tab with \t escape character ---
        self.getparams = re.compile('(?<=:)|(?<= |\t)\d*')


    ## Import a midi file into a dictionary and write correct delta and duration time.
    #
    #  Import a midi text file into a dictionary,
    #  and do formatting of the pitch, velocity and channel data.
    #  Leave timing data as is for later processing.
    #
    #  @param self The object pointer.
    #  @param inputfile The filename to be imported
    #  @return <the return-value of writeTime>
    #
    def importMidiTextFile(self, inputfile):

        index = 0
        tempdict = {}
        file = open(inputfile)

        for line in file:
            if self.getNoteLine.search(line) != None:
                index = index + 1
                # find the note number, velocity and channel
                noteNum = (self.getNoteNum.findall(line))
                noteVel = (self.getNoteVel.findall(line))
                noteCh = (self.getNoteCh.findall(line))
                delta = (self.getDelta.findall(line))
                # convert from listed string to int
                noteNum = self.convertStringInt(noteNum)
                noteVel = self.convertStringInt(noteVel)
                noteCh = self.convertStringInt(noteCh)
                delta = self.convertStringInt(delta)
                # store preliminary results in dict
                tempdict[index] = [noteCh,noteNum,noteVel,delta]
        return self.writeTime(tempdict)


    ## Write correctly formatted time data for delta and duration times.
    #  New delta time is the time until the next note on.
    #  Duration time is the time from a note on until a note off.
    #
    #  @param self The object pointer.
    #  @param dict dict
    #  @return <description of return>
    #
    def writeTime(self, dict):
    
        index2 = 0
        prevTime = 0
        tempdict = {}
        quarterTicks = 480.0 # number of ticks for a quarter note in a midi file
        for index,item in dict.iteritems():
            curTime = item[3]
            # write new delta time to event
            # store only note on, items with velocity not equal to zero
            # for note on, how long time to the next event
            # for note off, how long time since the previous event (note on)
            if item[2] > 0:
                # note on
                try:
                    # time until next event
                    nextTime = dict[index+2][3]
                    # write the delta time 
                    item[3] = (nextTime - curTime) / quarterTicks
                except:
                    # if no next event, default to minus one and fix later
                    item[3] = -1
                tempdict[index2] = item
                prevTime = curTime
                index2 = index2 + 1
            else:
                # note off
                tempdict[index2-1].append((curTime - prevTime)/quarterTicks)
                # fix delta time for the very last event, use note duration rounded up to an integer
                if tempdict[index2-1][3] == -1:
                    tempdict[index2-1][3] = math.ceil((curTime - prevTime)/quarterTicks)
        return tempdict


    ## Convert from the listed string format returned by re.findall, to an integer
    #
    #  @param self The object pointer.
    #  @param string The string to be converted.
    #  @return integer from the converted string
    #
    def convertStringInt(self, string):

        for i in string:
            try:
                num = int(i)
            except:
                pass
            return num


def test():
    '''
    a basic test to be run if the module is run as main
    '''
    filepre = sys.argv[1]
    inputfile = '%s.txt' %filepre
    midiFileReader = MidiFileReader()
    tempdict = midiFileReader.importMidiTextFile(inputfile)
    for index, event in tempdict.iteritems():
        print index, event


if __name__ == '__main__':
    test()
