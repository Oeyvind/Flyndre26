#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file theTime.py
## \brief The class holding timer and rhythm trigger functions.
## \author Øyvind Brandtsegg


# Needed to make class a thread
import threading
# Various system time functions
import time
# Need for list sorting
import bisect


## The class holding timer and rhythm trigger functions. 
# 
#  This also holds a queue of events to be executed in time, format for the 
#  queue is a list of events, with each event represented as a list with the
#  following format: [type, time, data]. The type field is a string, to be 
#  parsed in eventCaller.parseEvents(). Time is in beats and may be fractional.
#  The data field may contain several parameters (not as sublist).
#
class TheTime(threading.Thread):
     
    eventCaller = "instance of eventCaller class"


    ## The constructor.
    #
    #  @param self The object pointer.
    #  @param eventCaller A pointer to the eventCaller object.
    #  @param bpm The beats per minute for the beat counter. Default = 60.
    #
    def __init__(self, eventCaller, bpm=60):
        threading.Thread.__init__(self)
        self.eventCaller = eventCaller
        # Is the thread still running?
        self.isRunning = True
        self.timeResolution = 0.001 # millisecond resolution
        self.queue = []
        self.threadSafeQueue = [] # temporary queue acessed from other threads, will be copied to self.queue in self.run()
        self.beatCounter = 0.0 # counter for quarter notes at a given bpm
        self.fractionalBeat = 0 # counter for fractions of a beat
        self.bpm = bpm # the beats per minute for the beat counter
        self.timeNow = 0 #
        self.timeAtStart = time.clock()
        

    ## The main clock function, also polling the event queue.
    #
    #  @param self The object pointer.
    #
    def run(self):
        prevTime = 0
        nextBeatTime = 0
        
        # Execute this loop as long as self.isRunning == True
        while (self.isRunning):
            #copy threadsafe queue to self.queue
            for item in self.threadSafeQueue:
                timeStamp, event = self.threadSafeQueue.pop(0)
                self._insertQueue(timeStamp, event)
            # check current time
            timePerBeat = 60.0 / self.bpm
            self.timeNow = time.clock()
            # update beat counter
            if self.timeNow >= nextBeatTime:
                self.beatCounter += 1
                self.fractionalBeat = 0
                # print 'beatCounter', self.beatCounter
                nextBeatTime = self.timeNow + timePerBeat
            # update the fractional beat counter
            if self.timeNow >= prevTime + self.timeResolution:
                # check queue here, execute pending events in queue,
                if self.queue != []:
                    self.checkQueue(self.beatCounter+self.fractionalBeat)
                self.fractionalBeat += ((self.timeNow-prevTime)/timePerBeat)
                prevTime = self.timeNow
            time.sleep(0.01)


    ## Check if any events in the queue are due for execution.
    #
    #  Execute any events with timestamp <= timeNow. 
    #  Times are in beats and so will be relative to the current tempo in bpm, timeNow is a beat counter, and the beat counter may be fractional.
    #
    #  @param self The object pointer.
    #  @param beat <description of beat>
    #
    def checkQueue(self, beat):
        if self.queue == []:
            #print 'queue empty', self.queue, 'at time:', time.localtime(), self
            return
        if self.queue[0][0] <= beat:
            # print self.queue[0], 'the time is:', time.clock(), 'the beat is:', beat, 'fractional=', self.fractionalBeat
            self.eventCaller.parseEvent(self.queue.pop(0)[1])
            
            self.checkQueue(beat)


    ## Insert an event into the (threadsafe) queue, keeping the timeStamps in sorted order.
    #
    #  @param self The object pointer.
    #  @param timeStamp The time to insert the event at.
    #  @param event The event to insert.
    #
    def insertQueue(self, timeStamp, event):
        bisect.insort(self.threadSafeQueue, [timeStamp, event])
        #print 'inserted event at %f' %timeStamp


    ## Like insertQueue, but the time for the event is offset with the current beat time.
    #
    #  A time of 1 will be executed one beat into the future.
    #
    #  @param self The object pointer.
    #  @param timeStamp The time to insert the event at.
    #  @param event The event to insert.
    #
    def insertQueueWithOffset(self, timeStamp, event):
        '''
        Insert an event into the queue, keeping the timeStamps in sorted order. The time for the event is offset with the current beat time, so e.g. a time of 1 will be executed one beat into the future.
        '''
        timeStamp += (self.beatCounter + self.fractionalBeat)   
        bisect.insort(self.threadSafeQueue, [timeStamp, event])
        # print 'inserted event at %f' %timeStamp

    ## Insert an event into the (private) queue, keeping the timeStamps in sorted order.
    #
    #  @param self The object pointer.
    #  @param timeStamp The time to insert the event at.
    #  @param event The event to insert.
    #
    def _insertQueue(self, timeStamp, event):
        bisect.insort(self.queue, [timeStamp, event])
        #print 'inserted event at %f' %timeStamp


    ## Like insertQueue, but the time for the event is offset with the current beat time.
    #
    #  A time of 1 will be executed one beat into the future.
    #
    #  @param self The object pointer.
    #  @param timeStamp The time to insert the event at.
    #  @param event The event to insert.
    #
    def _insertQueueWithOffset(self, timeStamp, event):
        '''
        Insert an event into the queue, keeping the timeStamps in sorted order. The time for the event is offset with the current beat time, so e.g. a time of 1 will be executed one beat into the future.
        '''
        timeStamp += (self.beatCounter + self.fractionalBeat)   
        bisect.insort(self.queue, [timeStamp, event])
        # print 'inserted event at %f' %timeStamp


    ## Insert a list of timed events into the queue, transposing each event's timestamp relative to the "now" time.
    #
    #  @param self The object pointer.
    #  @param list The list of events to be inserted.
    #
    def insertListFromNow(self, list):
        for event in list:
            event[0] += (self.beatCounter + self.fractionalBeat)
            self.insertQueue(event[0], event[1:])
            
    ## Stops the thread from running, by setting isRunning = False.
    #
    def stop(self):
        self.isRunning = False
        print 'stopping time functions'



#########################
def test(type):
    '''
    a simple test
    '''
    # instantiate the class
    theTime = TheTime()

    if type == 1:
        theTime.bpm = 30
        # an example queue list, testing fractional beat time
        theTime.queue = [[2,'ding'],[3,'ding'],[4,'dong'],
                         [5,'bang'],[5.5, 'bang and a half'], [6, 'sizz']]
        theTime.start()
        time.sleep(13)
        theTime.stop()
        return
    else:
        # an example queue list
        theTime.queue = [[1,'ding'],[2,'dong'],[5,'bang'],[5.5, 'bang and a half'], [6, 'sizz'],
                          [8,'bonk'],[8,'bonk'],[8,'bonk'],[8,'bonk'],[9,'last one']]
        # take a copy of the queue, to test insertion of a copy later
        import copy
        queueCopy = copy.copy(theTime.queue)

        # start the time and queue function
        theTime.start()
        time.sleep(12)
        # insert event in realtime
        theTime.insertQueue(14, 'new event at 14')
        theTime.insertQueue(17, 'new event at 17')
        time.sleep(1)
        theTime.insertQueue(15, 'new event at 15')
        time.sleep(10)
        # insert list of events in realtime
        theTime.insertListFromNow(queueCopy)
        theTime.bpm = 160
        print 'tempo changed to 160'
        time.sleep(12)
        theTime.stop()

if __name__ == '__main__':
    test(1)
