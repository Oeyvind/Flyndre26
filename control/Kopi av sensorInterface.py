## \file sensorInterface.py
## \brief A separate thread for reading sensor values from the Barix barionet

import threading
import time
import socket
import sys

## This class keeps the Sensor interface thread running even if there is no connection to the physical interface via ethernet
#
#
class SensorInterface(threading.Thread):

    ## Class constructor.
    #
    #  @param self The object pointer.
    #
    def __init__(self, eventCaller):
        threading.Thread.__init__(self)
        self.eventCaller = eventCaller
        self.barionetHost = '192.168.0.13' # barionet adress
        self.barionetPort = 1999 # port
        self.exstreamerHost = '192.168.0.11' # barix exstreamer adress
        self.exstreamerPort = 12302 # port
        self.sensors = [['temperature', 501], ['light', 502], ['audience', 503]]
        self.exstreamerVolume = 20

        # The thread will terminate if this is set to False.
        self.isRunning = True
        
    ## This function is the main body of the class, which will run as long as the program is running.
    #
    #  @param self The object pointer.
    #
    def run(self):
        print "barix interface started"
        barionetConnected = 0
        exstreamerConnected = 0
        volume = 0
        # Keep on burnin'
        while(self.isRunning):
            
            #
            # for barionet
            #
            if barionetConnected == 0:
                try:
                    print 'creating socket for barionet'
                    # create a socket
                    barionet = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    # connect to barionet
                    barionet.connect((self.barionetHost, self.barionetPort))
                    barionetConnected = 1
                except:
                    print 'barionet connected' , barionetConnected
                    #pass
            else:
                try:
                    # get sensor values
                    for item in self.sensors:
                        barionet.send('getio, %i \r' %item[1])
                        data = barionet.recv(1000000) # read up to 1000000 bytes
                        self.eventCaller.setSensorData(item[0], data)
                        print 'sensor', item[0], data, '\n'
                except:
                    barionetConnected = 0
                    print 'no connection to barionet'
                    try:
                        # close the connection
                        barionet.close()
                    except:
                        pass
                        #print 'could not close barionet connection to enable reconnect' 

            
            #
            # for exstreamer
            #
            if exstreamerConnected == 0:
                try:
                    # create a socket
                    exstreamer = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    # connect to exstreamer
                    exstreamer.connect((self.exstreamerHost, self.exstreamerPort))
                    exstreamerConnected = 1
                except:
                    pass
            else:
                try:
                    # set volume on exstreamer
                    exstreamer.send('v=%i \r' %self.exstreamerVolume)
                    #print 'exstreamer volume set to: ', volume
                except:
                    exstreamerConnected = 0
                    #print 'no connection to exstreamer'
                    try:
                        # close the connection
                        exstreamer.close()
                    except:
                        pass
                        #print 'could not close exstreamer connection to enable reconnect' 
            
            time.sleep(1) # allow other threads to run
        # when thread quits, try to close the connection
        try:
            barionet.close()
            exstreamer.close()
            print 'barionet and exstreamer connections closed'
        except:
            pass
    

    ## Terminate this thread.
    #
    #  @param self The object pointer.
    #
    def stop(self):
        print 'stopping sensor interface'
        self.isRunning = False
        
        
###################################
# self test
'''
class TestSensors:
    def __init__(self):
        pass
    def setSensorData(sensor, data):
        print 'sensorTest:', sensor, data

eventCaller = TestSensors()
test = SensorInterface(eventCaller)
test.start()
#if _name_ == main: test()
'''