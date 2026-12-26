#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file markovLib.py
## \brief A markov chain implementation for single parameters of note events.
## \author Øyvind Brandtsegg


import random


## A markov chain implementation for single parameters of note events.
#
#  This is a revised markov implementation, after attending the WACM 05,
#  simpler and more flexible approach.
#
#  Use a separate instance of this class for analysis and markoiv chain generation 
#  for several parameters.    
#  The index of each event is stored with the parameter value in the stm,
#  so that filtering techniques such as cross correlation can be utilized on the output.
#  The STM for the markov process is generated from analysis of database melodies,
#  and/or it might be generated from realtime analysis of incoming data
#
class MarkovLib:

    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self):
        self.stm = {}
        self.input = {}
        self.history = [None, None, None] # the output history


    ## Analyze for transitions, put result in State Transition Matrix.
    #
    #  Each of the if clauses below represents analysis for different order markov chains.
    #
    #  @param self The object pointer.
    #  @param value <description of value>
    #  @param index <description of index>
    #
    def analyze(self, value, index):

        # append current event to self.input
        self.input[index] = value
        if index > 0:
            prevValue = self.input[index - 1]
            self.stm.setdefault(prevValue, []).append([value, index])
        if index > 1:
            prevValue2 = self.input[index - 2]
            self.stm.setdefault((prevValue2, prevValue), []).append([value, index])
        if index > 2:
            prevValue3 = self.input[index - 3]
            self.stm.setdefault((prevValue3, prevValue2, prevValue), []).append([value, index])
       

    ## Just returns the STM, for printing or inspection
    #
    #  @return The STM.
    #
    def getStm(self):

        return self.stm


    ## Randomly pick one member of a list.
    #
    #  @param alist A list.
    #  @return The random list entry.
    #
    def pickOne(self, alist):

        pick = random.randint(0, len(alist) -1)
        return alist[pick]                       
    

    ## Markov query function.
    #
    #  The previous variable may consist of a single number or of a tuple.
    #  If it's a tuple, you will have a markov chain with order equal to the size of the tuple.
    #
    #  @param self The object pointer.
    #  @param previous Previous note.
    #  @return Next value formatted as a list of [parameterValue, eventIndex]. None if no next value can be found.
    #
    def query(self, previous):

        try:
            return self.pickOne(self.getCandidates(previous))
        except:
            return None
    

    ## Gets the candidates
    #
    #  @param self The object pointer.
    #  @param previous Previous candidate.
    #  @return Candidates.
    #
    def getCandidates(self, previous):

        return self.stm.get(previous, None)


    ## Query for candidates for next value.
    #
    #  If no next value can be found,
    #  try with a lower order, determined by the length of the argument previous.
    #  The previous argument is a tuple of size 3 for 3rd order, size 2 for 2nd order etc.
    #
    #  @param self The object pointer.
    #  @param previous Previous note.
    #  @return Candidates formatted as a list of [parameterValue, eventIndex]. None if no next value can be found.
    #
    def getCandidatesDynamicOrder(self, previous):

        candidates = self.stm.get(previous, None)
        if candidates != None:
            return candidates
        # dynamic order goes here
        try:
            length = len(previous)
        except:
            length = 1
        while candidates == None:
            length = length -1                
            print "markov order temporary fall back to %i" %length
            if length > 1:
                previous = previous[-length:]
            elif length == 1:
                previous = previous[0]
            elif length == 0:
                previous = self.pickOne(self.stm.keys())
            else: # safety clause, in the rare that case stm is empty
                print 'no candidates, STM empty ?'
                return None
            candidates = self.stm.get(previous, None)
        # update history, improves markov order on next run
        if type(previous) == int or float:
            self.updateHistory(previous)
        else:
            for i in previous:
                self.updateHistory(i)
        return candidates


    ## Returns the highest index used so far.
    #
    #  Enables an external process to "sync up" on the correct index to use for input.
    #
    #  @param self The object pointer.
    #  @return The highest index.
    #
    def getLastIndex(self):

        return max(self.input.keys())


    ## Get next markov note
    #
    #  @param self The object pointer.
    #  @param order Markov order to use.
    #  @return Markov seed.
    #
    def getNext(self, order):

            if order > 3:
                print "currently not supporting higher than 3rd order markov chain"
                order = 3
            if order == 3:
                queryValue = tuple(self.history[-3:])
                seed = self.query(queryValue)
                if seed == None:
                    print "fall back to 2nd order"
                    order = 2
            if order == 2:
                queryValue = tuple(self.history[-2:])
                seed = self.query(queryValue)
                if seed == None:
                    print "fall back to 1st order"
                    order = 1
            if order == 1:
                queryValue = self.history[-1]
                seed = self.query(queryValue)
                if seed == None:
                    print "fall back to Zero order"
                    order = 0
            if order == 0:
                # pick a random seed
                queryValue = self.pickOne(self.stm.keys())
                seed = self.query(queryValue)
            seed = seed[0] # get rid of index
            # print "queryValue", queryValue
            self.updateHistory(seed)
            return seed


    ## Update history queue
    #
    #  @param self The object pointer.
    #  @param new New entry.
    #
    def updateHistory(self, new):
        """update history queue"""
        self.history.append(new)
        self.history.pop(0)    




##################################################


#;example stm
#; {a : a b b a a c))
#;  b : c c b c a,
#;  c : a d,
#;  d : a b d c a}

test_input = { 0:[60,70,500],
               1:[62,65,500],
               2:[64,70,250],
               3:[65,70,250],
               4:[66,75,500],
               5:[65,75,125],
               6:[67,70,125],
               7:[69,65,250],
               8:[64,75,250],
               9:[62,70,125],
               10:[60,70,125],
               11:[62,65,500]}

test_input_format = ['pitch', 'velocity', 'delta']



def test():
    """ test function for the markov functions"""
#    parameter = 'delta' #'velocity' #'pitch'

# create instances
    markovPitch = MarkovLib()
    markovVelocity = MarkovLib()
    markovDelta = MarkovLib()

# analyze    
    for index,event in test_input.iteritems():
        markovPitch.analyze(event[0], index)
        markovVelocity.analyze(event[1], index)
        markovDelta.analyze(event[2], index)

    print "markovPitch.getStm()", markovPitch.getStm()
    print "query=60", markovPitch.getCandidates(60)
    print "markovVelocity.getStm()", markovVelocity.getStm()
    print "markovDelta.getStm()", markovDelta.getStm()

#Pitch
    # get random seed
    print "Pitch", markovPitch.getNext(0)

    # first order query
    for i in range(1,20):
        print markovPitch.getNext(1)
    # 2nd order query
    for i in range(1,20):
        print markovPitch.getNext(2)
    # 3rd order query
    for i in range(1,20):
        print markovPitch.getNext(3)

#Velocity
    # get random seed
    print "Velocity", markovVelocity.getNext(0)

    # first order query
    for i in range(1,20):
        print markovVelocity.getNext(1)
    # 2nd order query
    for i in range(1,20):
        print markovVelocity.getNext(2)
    # 3rd order query
    for i in range(1,20):
        print markovVelocity.getNext(3)

#Deltatime
    # get random seed
    print "Delta", markovDelta.getNext(0)

    # first order query
    for i in range(1,20):
        print markovDelta.getNext(1)
    # 2nd order query
    for i in range(1,20):
        print markovDelta.getNext(2)
    # 3rd order query
    for i in range(1,20):
        print markovDelta.getNext(3)

