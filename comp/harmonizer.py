#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file harmonizer.py
## \brief A simple harmonizer, may be easily adapted to interval vector chord structures.
## \author Øyvind Brandtsegg

import copy
import intervalVectorsAsPcsets
# This global instantiation should not be here, should be inside class.
from util.listOperations import *


## Vector harmonizer
#
#  A simple harmonizer, may be easily adapted to interval vector chord structures.
#  Voice rules control the picking of next chord voicing.
#  The module takes (note number) and (chord structure) as input,
#  
#  Takes a note and an intervalVector, outputs the note and a voiced chord.
#  Assumes knowledge of the previous chord (melody + harmonizing notes).
#  The note is harmonized according to the following voice leading rules:
#  1. Use shortest possible path for voice leading (score = sum of semitone steps)
#  2. Use common tones if possible (score = -2)
#  3. Avoid parallel motion simultaneously in all voices (score = +5)
#  4. Avoid repeating the exact same chord if possible (score = +1)
#  5. Avoid going back to the second previous chord if possible (score = +2)
#  
#  A number of alternatives for "next chord" is created using the interval vector,
#  each of these alternatives is given a score according to the rules stated above.
#  The alternative with the *lowest* score is chosen as the harmonizing chord
#  
#  Additional rules, range control:
#  Set a range for each voice.
#  6. If voice is "a little" outside its range, score = +1
#      - "a little" might be defined as 3 semitones
#  7. If voice is "somewhat" out of range, score = +2
#  8. If voice is "way out" of range, score = +3
#  9. If the voice in the previous chord was out of range,
#     and the current chord will make it go even further out of range, score = +5
#  
class VectorHarmonizer:    
    
    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        
        self.iVP = intervalVectorsAsPcsets.PcsetFromIntervalVector()
        
        # default values for giving a score to the different chord alternatives
        # Do Not adjust these values here, but send parameter updates to this class from the calling class
        self.previousMelodynote = [60]      # previous melody note, used for checking parallel motion
        self.previousChord = [59, 64]       # harmonizing notes, 2 notes for 3-voice harmony
        self.secondPreviousChord = [59, 64] # store second previous, for history control (not toggle back and forth between two chords)
        self.commonToneScore = -2           # negative values give preference to using chords that has common tones with self.previousChord
        self.parallelMotionScore = 5        # positive values helps avoid "all voice" parallel motion
        self.chordRepeatScore = 5           # positive values indicate preference for not repeating previous chord
        self.chordToggleScore = 4           # positive values indicate preference for not going back to second previous chord
        self.voiceRangeScore = 4            # positive values indicate better range control, interacts with self.voiceRangeBorder (effectively: rangeScore divided by rangeBorder)
        self.voiceRangeGravity = 0.5           # as above, for voices in the "gravity field", keeping them from moving further out of range
        self.voiceRangeBorder = 7           # number of semitones in voice "gravity field" outside of bounds set by high and low notes for each voice
                                            # The algorithm attempts to attract voices playing in the gravity field into the normal range
        self.voiceRange = [[36,96],         # List of [lower, upper] border of normal voice ranges, midi note number
                           [36,96],         # for voice 2
                           [36,96],         # for voice 3
                           [36,96],         # etc.
                           [36,96],
                           [36,96]]          
        

    ## The actual harmonizer function to be called.
    #
    #  @param self The object pointer.
    #  @param note The base note to harmonize over.
    #  @param intervalVector The interval vector to harmonize according to.
    #  @return The resulting chord.
    #
    def harmonize(self, note, intervalVector):

        chordAlternatives = {}
        # find all chord alternatives, store in dictionary
        # using the transposed pcset as key, and a score as value
        for pcset in self.iVP.getPcsets(intervalVector):
            # get rid of the zero in the pcset,
            # as this equals the melody note and should not be treated as harmony
            pcset = pcset[1:]
            # transpose the rest of the pcset so that the melody note is the "fundamental" of the set
            pcset = [n + (note % 12) for n in pcset]            
            # expand this pitch set by finding all valid inversions and tranpositions
            notes = self.findAllValidInversions(pcset)
            chords = findAllCombinationsListOfLists(notes)
            for chord in chords:
                # get a score by counting semitone distance as sum for all voices.
                semitoneScore = sum(self.semitoneCount(chord))
                # check for common tones, and adjust score accordingly
                commonScore = self.commonNotesCheck(chord)
                # check for parallel motion
                parallelScore = self.parallelCheck(note, chord)
                # check for repeat of previous chord, and for toggle back to second previous chord
                historyScore = self.chordHistoryCheck(chord)
                # range checking for each voice
                voiceRangeScore = self.voiceRangeCheck(chord)
                # add up all intermediate scores
                score = semitoneScore + commonScore + parallelScore + historyScore + voiceRangeScore
                # put chord in dictionary with it's total score
                chordAlternatives[tuple(chord)] = score

        # To choose chord:
        scorelist = chordAlternatives.values()
        keylist = chordAlternatives.keys()
        minScoreIndex = scorelist.index(min(scorelist))
        chord = list(keylist[minScoreIndex])
#        print "note", note, "chord", chord, "previousChord", self.previousChord, "2ndpreviousChord", self.secondPreviousChord
        # Update previous and second previous chords, and previous melodynote
        self.previousMelodynote = note                  # previous melody note, used for checking parallel motion
        self.secondPreviousChord = self.previousChord   # store second previous, for history control (not toggle back and forth between two chords)
        self.previousChord = chord                      # update previous with currently chosen chord
        return chord        


    ## Finds inversions and transpositions.
    #
    #  Find all valid inversions and tranpositions related to the previous chord,
    #  so that the maximum leap for any single voice is one octave.
    #  Returns a list of chords.
    #
    #  @param self The object pointer.
    #  @param pcset <description of pcset>
    #  @return Valid notes.
    #
    def findAllValidInversions(self, pcset):

        # make all possible rotations and transformations,
        pcsets = allPermutations(pcset)
        notes =[]
        # find all octaviations of pitches, within octave range from previous pitch in voice
        for pcset in pcsets:
            for i in range(0,len(pcset)):
                pc = pcset[i]
                tempNotes= []
                # transpose up by octaves until within one octave range below previous chord note
                while pc < (self.previousChord[i] - 12):
                    pc = pc + 12
                tempNotes.append(pc)
                # continue transposing, stop when exceeding one octave range above previous chord note
                while pc <= self.previousChord[i]:
                    pc = pc + 12
                    tempNotes.append(pc)
                notes.append(tempNotes)
        return notes


    ## Returns the total distance in semitones from self.previousChord to chord
    #
    #  @param self The object pointer.
    #  @param chord The chord to analyze.
    #  @return The list of distances.
    #
    def semitoneCount(self, chord):

        distancelist = []
        for i in range(0, len(self.previousChord)):
            try:
                # count the number of semitones from previous note to this note
                distance = abs(chord[i] - self.previousChord[i])
            except:
                # in case size of chord has changed
                distance = 0
            distancelist.append(distance)
        return distancelist


    ## Checks for common notes between self.previousChord and chord.        
    #
    #  @param self The object pointer.
    #  @param chord The chord to analyze.
    #  @return The list of common notes.
    #
    def commonNotesCheck(self, chord):

        # added score (or penalty) for common tones
        commonNoteScore = 0
        for i in range(0, len(self.previousChord)):
            try:
                if chord[i] == self.previousChord[i]:
                    commonNoteScore = 1
            except:
                # in case size of chord has changed
                pass
        return commonNoteScore * self.commonToneScore


    ## Checks for parallel motion in voice leading.        
    #
    #  @param self The object pointer.
    #  @param note <description of note>
    #  @param chord The chord to analyze.
    #  @return A single score value if parallel motion detected, zero if no parallel motion.
    #
    def parallelCheck(self, note, chord):

        newchord = copy.copy(chord)
        newchord.append(note)
        oldchord = copy.copy(self.previousChord)
        oldchord.append(self.previousMelodynote)
        direction = 0
        for i in range(0, len(oldchord)):
            try:
                semitones = newchord[i] - oldchord[i]
                if semitones > 0:
                    direction = direction + 1
                elif semitones < 0 :
                    direction = direction - 1
            except:
                pass
        if direction/len(oldchord) >= 1 or direction/len(oldchord) <= -1:
            return self.parallelMotionScore
        else:
            return 0


    ## Check for exact repeat of previous or second previous chord.
    #
    #  @param self The object pointer.
    #  @param chord The chord to analyze.
    #  @return A single score value (sum of the two tests) if repeats found, zero if no repeats.
    #
    def chordHistoryCheck(self, chord):

        historyScore = 0
        if chord == self.previousChord:
            historyScore = self.chordRepeatScore
        if chord == self.secondPreviousChord:
            historyScore = historyScore + self.chordToggleScore
        return historyScore


    ## Checks the voice range for each voice in chord.
    #
    #  If a note is outside of the specified upper or lower border for normal range,
    #  it is considered to be in the "gravity field" for the voice.
    #  The algorithm gives a penalty to chord suggestions that make the voice go into the gravity field.
    #  The further into the gravity field, the higher the penalty,
    #  allowing for "slightly out of range" voices.
    #  The full suggested range for a voice could be considered to be "specified range + gravity field",
    #  but there's no guarantee that out of range notes will not occur. Under normal circumstances, one should not get many of them though.
    #  If it is already in the gravity field,
    #  chord suggestions that make the voice go even further out of range are given additional penalty.
    #  
    #  @param self The object pointer.
    #  @param chord The chord to analyze.
    #  @return The resulting penalties.
    #
    def voiceRangeCheck(self,chord):

        if len(chord) > len(self.voiceRange):
            # the range checking are limited to 6 voices, this is a soft limit,
            # add more sublists to self.voiceRange to get more voices
            print "WARNING: range control for %i first voices only)" %len(self.voiceRange)

        penalties = 0
        for i in range(0, len(chord)):
            # reset penalties
            rangePenaltyLo = 0
            rangePenaltyHi = 0
            rangeGravityLo = 0
            rangeGravityHi = 0

            # test if the note is within any of the upper or lower gravity field,
            # essentially, if it is out of voice range
            fieldLo = chord[i] - self.voiceRange[i][0]
            fieldHi = self.voiceRange[i][1] - chord[i]
            # Calculate penalty based on how far into the field the note is
            if fieldLo < 0:
                rangePenaltyLo = (float(abs(fieldLo))/self.voiceRangeBorder)
            if fieldHi < 0:
                rangePenaltyHi = (float(abs(fieldHi))/self.voiceRangeBorder) 
            # Additional penalty for moving further away from allowed range, further into the gravity field.
            # The previous chord note acts as a "zero gravity" threshold,
            # giving no gravity penalty if the new note moves inwards towards the allowed voice range
            if rangePenaltyLo > 0:
                gravityZero = self.previousChord[i] - self.voiceRange[i][0]
                if gravityZero < 0: gravityZero = 0
                rangeGravityLo = (self.previousChord[i] - chord[i]) - gravityZero
            if rangePenaltyHi > 0:
                gravityZero = self.voiceRange[i][1] - self.previousChord[i]
                if gravityZero < 0: gravityZero = 0
                rangeGravityHi = (chord[i] - self.previousChord[i]) - gravityZero
            penalties = penalties + \
                        ((rangePenaltyLo + rangePenaltyHi) * self.voiceRangeScore) + \
                        ((rangeGravityLo + rangeGravityHi) * self.voiceRangeGravity)
        return penalties



            
def test():
    vh = VectorHarmonizer()
    vh.previousMelodynote = [60]      
    vh.previousChord = [71, 55]#[44, 79]
    vh.secondPreviousChord = [71, 67]#[44, 79]
#    vh.voiceRange[0] = [60,77] # for voice 1
#    vh.voiceRange[1] = [60,77] # for voice 2
    
    vh.harmonize(60, (1,0,0,1,1,0))
    vh.harmonize(62, (1,0,0,1,1,0))
    vh.harmonize(63, (1,0,0,1,1,0))
    vh.harmonize(64, (1,0,0,1,1,0))
    vh.harmonize(64, (1,0,0,1,1,0))
    vh.harmonize(64, (1,0,0,1,1,0))
    vh.harmonize(65, (1,0,0,1,1,0))
    vh.harmonize(64, (1,0,0,1,1,0))
    vh.harmonize(65, (1,0,0,1,1,0))
    vh.harmonize(64, (1,0,0,1,1,0))
    vh.harmonize(64, (1,0,0,1,1,0))


if __name__ == '__main__' :
    test()
