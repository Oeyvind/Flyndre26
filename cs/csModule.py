## \file csModule.py
## \brief A separate thread which keeps Csound output going.

#import threading
# Import wxPython here for wxYield()
#from wxPython.wx import *
import time
import csnd
import threading

## This class keeps the Csound output going.
#
#  The Csound function PerformKsmps() needs to be called continously for Csound to process data and output sound, and this is the sole purpose of this thread.
#
class CsoundRoutine:

    # Class variable to hold an instance of the Csound interface
    csound = "instance of our Csound object"

    ## Class constructor.
    #
    #  @param self The object pointer.
    #  @param csound Instance of Csound interface object.
    #  @param commandline The command parameters to send to Csound.
    #
    def __init__(self, csound, commandline):
        self.csound = csound
        self.commandline = commandline
        self.performanceThread = csnd.CsoundPerformanceThread(self.csound)
        print "csound loaded"
        
    ## This function is the main body of the class, which will run as long as the program is running.
    #
    #  @param self The object pointer.
    #
    def runCsound(self):
        # Embed an orchestra in this script.
        self.csound.setOrchestra('''#include 'flyndra.orc'
        ''')
        # And a score.
        self.csound.setScore('''#include 'flyndra.sco'
        ''')
        # Command line
        self.csound.setCommand('''%s''' %self.commandline)
        # Export the orc and sco.
        self.csound.exportForPerformance()
        # Start the performance.
        self.csound.compile()

        self.performanceThread.Play()

    ## Terminate this thread.
    #
    #  @param self The object pointer.
    #
    def stop(self):
        print '*** calling csound stop and cleanup'
        self.performanceThread.Stop()
        self.performanceThread.Join()
        self.csound.Cleanup()
        self.csound.Reset()
        print 'csound cleanup ok'