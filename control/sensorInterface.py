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
        self.barionetHost = '84.16.221.169' # barionet adress
        self.barionetPort = 1997 # port
        self.sensors = [['light', 501], ['temperature', 601]]#, ['audience', 504]]

        # The thread will terminate if this is set to False.
        self.isRunning = True
        
    ## This function is the main body of the class, which will run as long as the program is running.
    #
    #  @param self The object pointer.
    #
    def run(self):
        print "barix interface started"
        barionetConnected = 0
        # Keep on burnin'
        while(self.isRunning):
            
            #
            # for barionet
            #
            if barionetConnected == 0:
                try:
                    print 'creating socket for barionet at time :', time.localtime()
                    # create a socket
                    barionet = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    # connect to barionet
                    barionet.connect((self.barionetHost, self.barionetPort))
                    barionetConnected = 1
                except:
                    print 'could not connect to barionet'
            else:
                try:
                    # get sensor values
                    for item in self.sensors:
                        barionet.send('interval, 0 \r') # do not let the barionet send any data unless it's polled
                        barionet.send('getio, %i \r' %item[1])
                        data = barionet.recv(1000000) # read up to 1000000 bytes
                        #print 'sensorInterface', data
                        
                        if 'state,' in data[:7]:   # filter data from sensor interface, allow only data starting with 'state,5' (sensor channels 501 to 504)
                            try:
                                sensorChannel = int(data[6:9]) # isolate the sensor channel part of the data (e.g. 'state,503,757')
                                sensorName = item[0]
                                try:
                                    value = int(data [10:])
                                    #print 'sensor', sensorName, value
                                    if value < 1025: # extra safety in case several values have been garbled/appended to string
                                        self.eventCaller.setSensorData(sensorName, value)
                                except:
                                    print 'sensor data parsing 2', data
                            except:
                                print 'sensor data parsing', data
                        time.sleep(0)
                        
                except:
                    barionetConnected = 0
                    print 'no connection to barionet at time:', time.localtime()
                    try:
                        # close the connection
                        barionet.close()
                    except:
                        pass
                        #print 'could not close barionet connection to enable reconnect' 
            
            time.sleep(1) # allow other threads to run
        # when thread quits, try to close the connection
        try:
            barionet.close()
            #exstreamer.close()
            print 'barionet connection closed'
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