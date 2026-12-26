#!/usr/bin/python
# -*- coding: latin-1 -*-

## \file main.py
## \brief Main executable file of the program, which starts everything.
##
## \mainpage ImproSculpt
## ImproSculpt is a modular system for realtime algorithmic composition and improvisation.
##
## \section overview Overview 
## <placeholder>
##
## \section what What is it?
## <placeholder>
##
## \section motivation Motivation
## <placeholder>


# import wxPython for use with the GUI
from wxPython.wx import *
# import our GUI class
from ui.gui import *
# import MIDI handling code
from ui.midiControl import *
# import eventCaller class
from control.eventCaller import *
# import sensorInterface Class
from control.sensorInterface import *

# instantiate the EventCaller class (needs instances of csound, thetime)
evtCaller = EventCaller()

# instantiate the SensorInterface class (needs instance of event caller)
sensorInterface = SensorInterface(evtCaller)
evtCaller.sensorInterface = sensorInterface # put pointer to sensor interface into event caller)

# instantiate the MIDI controller
midiControl = MidiControl(evtCaller)

# Create an nstance of the wxPython application class
application = wxPySimpleApp()

# Create an instance of the main window frame for the GUI
frame = wxFrame( None, -1, "Csound Controller",  pos=(2,2))

# Instantiate the GUI class
gUI = GUI(frame, evtCaller)

# Display GUI window to the user
frame.Show(True)

# Start the various threads of the program
evtCaller.startThreads()

# Initializes values such as master volume
evtCaller.initValues()

# set GUI context for event caller
evtCaller.setGui(gUI)

# Starts the program's main loop, code execution halts here until GUI window is closed
application.MainLoop()

print '******************* Mainloop exited ****************************'


