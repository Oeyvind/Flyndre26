#!/usr/bin/python
# -*- coding: latin-1 -*-

##\file gui.py
##\brief A class that creates a ControlPanel GUI and passes the values of all GUI-input to eventCaller for proper handling.
##\author Øyvind Brandtsegg


from wxPython.wx import *
from wxPython.gizmos import *
import time # for debug, can be removed later

# GUI element IDs
# (should ideally be inside the class)
ID_audienceSensor = 1
ID_applicationIdle = 2
ID_applicationActive = 3

ID_TXT_CSEVENT = 5
ID_TXT_BPM = 6
ID_MARKOVORDER = 8

ID_TXT_IMPORTSONG = 11
ID_TXT_REWRITEEVTSIGN = 12

ID_MasterLevel = 29
#ID_VoiceGroupStart = 30
#ID_VoiceGroupStop = 31
ID_VoiceGroupStartNum = 32
ID_ListBusChan = 33
ID_VoiceGroupControlNum = 34
ID_VoiceGroupReverbSend = 35
ID_VoiceGroupLevel = 36
#ID_VoiceGroupPitch = 37


ID_MARKOVSTART1 = 40
ID_MARKOVSTART2 = 41
ID_MARKOVSTART3 = 42
ID_MARKOVSTOP = 43
ID_MARKOVTYPE = 44
ID_MarkovVoiceRange = 45
ID_MarkovOutOfRangeScore = 46
ID_MarkovEventSignificance = 47
ID_MarkovIndexFollowScore = 48
ID_MarkovHarmonicScore = 49
ID_MarkovHarmonicSet = 50

ID_MARKOVSTOP1 = 64
ID_MARKOVSTOP2 = 65
ID_MARKOVSTOP3 = 66

# cloud play parameters
ID_cloudPlay = 101 
ID_cloudDuration = 102
ID_cloudTranspScale = 103
ID_cloudMasterAmp = 107
ID_cloudRateScale = 108
ID_cloudTurbulence = 109
ID_cloudTransparency = 110
ID_cloudReverb1 = 111
ID_cloudReverb2 = 112
ID_cloudReverb3 = 113
ID_cloudReverb4 = 114
ID_cloudPan1 = 115
ID_cloudPan2 = 116
ID_cloudPan3 = 117
ID_cloudPan4 = 118
ID_cloudDelay1 = 119
ID_cloudDelay2 = 120
ID_cloudDelay3 = 121
ID_cloudDelay4 = 122
ID_cloudXTime = 123
ID_cloudXWave = 124
ID_cloudPresetMenu = 125
ID_cloudSequence = 126
ID_cloudSequencePlay = 127
ID_cloudSequenceStop = 128
ID_cloudReverb = 129
ID_cloudDelay = 130
ID_cloudWidth = 131
ID_cloudSequenceSave = 132
ID_cloudSequenceRecall = 133
ID_cloudSequenceName = 134
ID_cloudWave1 = 135
ID_cloudWave2 = 136
ID_cloudWave3 = 137
ID_cloudWave4 = 138

# Tidal water sound parameters
ID_NOISESTART = 201
ID_NOISESTOP = 202
ID_FilterBw = 204
ID_FilterBaseFreq = 205
ID_GlissSpeed = 206
ID_GlissRange = 207
ID_NoiseVariance = 208
ID_NoiseFreq = 209
ID_beadSize = 216
ID_density = 217
ID_decay = 218
ID_brightness = 219
ID_pitchSpread = 220
ID_deltaNorm = 221
ID_deltaVariation = 222

# rule chorale parameters
ID_Chorale1Start = 301
ID_Chorale2Start = 302
ID_Chorale3Start = 303
ID_Chorale4Start = 304
ID_Chorale5Start = 305
ID_Chorale1Stop = 306
ID_Chorale2Stop = 307
ID_Chorale3Stop = 308
ID_Chorale4Stop = 309
ID_Chorale5Stop = 310
ID_RuleChoraleIntervalSeries = 311
ID_RuleChoraleVoiceRange = 312
ID_RuleChoraleHarmonicIntervalSet = 313
ID_RuleChoraleHarmonicScoreWeight = 314
ID_RuleChoraleMutationTypeScores = 315
ID_RuleChoraleChangeMutationTypeScore = 316
ID_RecordEnableRuleChoraleIntervalSeries = 317
ID_ChoraleInstrVoice1 = 320
ID_ChoraleInstrVoice2 = 321
ID_ChoraleInstrVoice3 = 322
ID_ChoraleInstrVoice4 = 323
ID_ChoraleInstrVoice5 = 324

# randample parameters
ID_randsampleStart = 401
ID_randsampleStop = 402

# input parameters
ID_waterLevel = 901
ID_waterSpeed = 902
ID_waterDirection = 903
ID_moonPhase = 905
ID_lightIntensity = 907
ID_lightAverage = 908
ID_temperature = 909
ID_temperatureAverage = 910


## Creates a ControlPanel graphical user interface and passes the values of all user input to eventCaller for proper handling.
#
#  Inherit from standard wx.Panel.
#
class GUI(wxPanel):

    # GUI controls, declared as class variables
    brightnessCtrl = None
    brightnessLabel = None
    ccAutoCompValCtrl = None
    ccCompareValueCtrl = None
    ccCompareValueLabel = None
    chorale1StartCtrl = None
    chorale2StartCtrl = None
    chorale3StartCtrl = None
    chorale4StartCtrl = None
    chorale5StartCtrl = None
    choraleStopCtrl = None
    crossCorrLabel = None
    crossCorrParamCtrl = None
    crossCorrTendencyCtrl = None
    csoundEventCtrl = None
    csoundEventLabel = None
    decayCtrl = None
    decayLabel = None
    deltaNormCtrl = None
    deltaNormLabel = None
    deltaVariationCtrl = None
    deltaVariationLabel = None
    densityCtrl = None
    densityLabel = None
    importSongCtrl = None
    importSongLabel = None
    listBusChanCtrl = None
    markovHistoryCtrl = None
    markovHistoryLabel = None
    markovOrderCtrl = None
    markovStartCtrl = None
    markovStopCtrl = None
    markovTypeCtrl = None
    masterLevelCtrl = None
    masterLevelLabel = None
    noiseStartCtrl = None
    noiseStopCtrl = None
    pitchSpreadCtrl = None
    pitchSpreadLabel = None
    rewriteEventSignificanceCtrl = None
    rewriteEventSignificanceLabel = None
    soundTypeCtrl = None
    tempoBpmCtrl = None
    tempoBpmLabel = None
    voiceGroupControlNumCtrl = None
    voiceGroupLevelCtrl = None
    voiceGroupLevelLabel = None
    voiceGroupPitchCtrl = None
    voiceGroupPitchLabel = None
    voiceGroupReverbSendCtrl = None
    voiceGroupReverbSendLabel = None
    voiceGroupStartCtrl = None
    voiceGroupStartNumCtrl = None
    voiceGroupStopCtrl = None
    waterLevelCtrl = None
    waterLevelLabel = None
    cloudPlay = None
    cloudDuration = None
    cloudTranspScale = None
    cloudMasterAmp = None
    cloudRateScale = None
    cloudTurbulence = None
    cloudTransparency = None

    
    # Other class variables
    eventCaller = "instance of EventCaller class"


    ## The constructor.
    #
    #  Overide the standard wx.Panel constructor.
    #
    #  @param self The object pointer.
    #  @param parent The wxFrame the GUI is placed on.
    #  @param eventCaller The eventCaller object to where GUI-inputs are passed.
    #
    def __init__(self, parent, eventCaller):
        

        # call the parent classes constructor to begin with 
        wxPanel.__init__( self, parent, -1)    

        self.eventCaller = eventCaller
        self.eventCaller.setGui(self)
        # close window function
        EVT_CLOSE(parent, self.onCloseWindow)

        # define some GUI widgets, to be added to a Sizer later

        # text box
        self.csoundEventCtrl = wxTextCtrl(self, ID_TXT_CSEVENT, "", (0, 0))
        EVT_TEXT_ENTER(self, ID_TXT_CSEVENT, self.onCsoundEventEnter)
        self.csoundEventLabel = wxStaticText(self, -1, "csound event", (0, 0))

        self.tempoBpmCtrl = wxTextCtrl(self, ID_TXT_BPM, "", (0, 0), (60, 20) )
        EVT_TEXT_ENTER(self, ID_TXT_BPM, self.onTempoBpmEnter)
        self.tempoBpmLabel = wxStaticText(self, -1, "tempo bpm", (0, 0))

        self.importSongCtrl = wxTextCtrl(self, ID_TXT_IMPORTSONG, "", (0, 0))
        EVT_TEXT_ENTER(self, ID_TXT_IMPORTSONG, self.onImportSongEnter)
        self.importSongLabel = wxStaticText(self, -1, "import song", (0, 0))

        self.rewriteEventSignificanceCtrl = wxTextCtrl(self, ID_TXT_REWRITEEVTSIGN, "", (0, 0))
        EVT_TEXT_ENTER(self, ID_TXT_REWRITEEVTSIGN, self.onRewriteEventSignificanceEnter)
        self.rewriteEventSignificanceLabel = wxStaticText(self, -1, "rewrite event significance", (0, 0))

        self.markovVoiceRangeCtrl = wxTextCtrl(self, ID_MarkovVoiceRange, "55,75", (0, 0))
        EVT_TEXT_ENTER(self, ID_MarkovVoiceRange, self.onMarkovVoiceRange)
        self.markovVoiceRangeLabel = wxStaticText(self, -1, "markov voice range", (0, 0))

        self.markovOutOfRangeScoreCtrl = wxTextCtrl(self, ID_MarkovOutOfRangeScore, "-3.0", (0, 0))
        EVT_TEXT_ENTER(self, ID_MarkovOutOfRangeScore, self.onMarkovOutOfRangeScore)
        self.markovOutOfRangeScoreLabel = wxStaticText(self, -1, "out of range score", (0, 0))

        self.markovEventSignificanceScoreCtrl = wxTextCtrl(self, ID_MarkovEventSignificance, "1.0", (0, 0))
        EVT_TEXT_ENTER(self, ID_MarkovEventSignificance, self.onMarkovEventSignificanceScore)
        self.markovEventSignificanceScoreLabel = wxStaticText(self, -1, "event significance score", (0, 0))

        self.markovIndexFollowScoreCtrl = wxTextCtrl(self, ID_MarkovIndexFollowScore, "1.0", (0, 0))
        EVT_TEXT_ENTER(self, ID_MarkovIndexFollowScore, self.onMarkovIndexFollowScore)
        self.markovIndexFollowScoreLabel = wxStaticText(self, -1, "index following score", (0, 0))

        self.markovHarmonicScoreCtrl = wxTextCtrl(self, ID_MarkovHarmonicScore, "1.0", (0, 0))
        EVT_TEXT_ENTER(self, ID_MarkovHarmonicScore, self.onMarkovHarmonicScore)
        self.markovHarmonicScoreLabel = wxStaticText(self, -1, "harmonic relations score", (0, 0))

        self.markovHarmonicSetCtrl = wxTextCtrl(self, ID_MarkovHarmonicSet, "0,1,1,4,4,3,0,3,4,4,1, 1", (0, 0),(135,20))                
        EVT_TEXT_ENTER(self, ID_MarkovHarmonicSet, self.onMarkovHarmonicSet)
        self.markovHarmonicSetLabel = wxStaticText(self, -1, "harmonic interval set", (0, 0))

        self.ruleChoraleIntervalSeriesCtrl = wxTextCtrl(self, ID_RuleChoraleIntervalSeries, "1,4,-1,-2", (0, 0),(160,20))
        EVT_TEXT_ENTER(self, ID_RuleChoraleIntervalSeries, self.onRuleChoraleIntervalSeries)
        self.ruleChoraleIntervalSeriesLabel = wxStaticText(self, -1, "interval series", (0, 0))

        self.ruleChoraleVoiceRangeCtrl = wxTextCtrl(self, ID_RuleChoraleVoiceRange, "48,84", (0, 0))
        EVT_TEXT_ENTER(self, ID_RuleChoraleVoiceRange, self.onRuleChoraleVoiceRange)
        self.ruleChoraleVoiceRangeLabel = wxStaticText(self, -1, "voice range", (0, 0))

        self.ruleChoraleHarmonicIntervalSetCtrl = wxTextCtrl(self, ID_RuleChoraleHarmonicIntervalSet, "0,1,1,4,4,3,0,3,4,4,1,1", (0, 0),(135,20))
        EVT_TEXT_ENTER(self, ID_RuleChoraleHarmonicIntervalSet, self.onRuleChoraleHarmonicIntervalSet)
        self.ruleChoraleHarmonicIntervalSetLabel = wxStaticText(self, -1, "harmonic interval set", (0, 0))

        self.ruleChoraleHarmonicScoreWeightCtrl = wxTextCtrl(self, ID_RuleChoraleHarmonicScoreWeight, "1", (0, 0))
        EVT_TEXT_ENTER(self, ID_RuleChoraleHarmonicScoreWeight, self.onRuleChoraleHarmonicScoreWeight)
        self.ruleChoraleHarmonicScoreWeightLabel = wxStaticText(self, -1, "harmonic score", (0, 0))

        self.ruleChoraleMutationTypeScoresCtrl = wxTextCtrl(self, ID_RuleChoraleMutationTypeScores, "4,3,2,1", (0, 0))
        EVT_TEXT_ENTER(self, ID_RuleChoraleMutationTypeScores, self.onRuleChoraleMutationTypeScores)
        self.ruleChoraleMutationTypeScoresLabel = wxStaticText(self, -1, "mutation type scorelist", (0, 0))

        self.ruleChoraleChangeMutationTypeScoreCtrl = wxTextCtrl(self, ID_RuleChoraleChangeMutationTypeScore, "-1", (0, 0))
        EVT_TEXT_ENTER(self, ID_RuleChoraleChangeMutationTypeScore, self.onRuleChoraleChangeMutationTypeScore)
        self.ruleChoraleChangeMutationTypeScoreLabel = wxStaticText(self, -1, "change mutation score", (0, 0))

        self.cloudDurationCtrl = wxTextCtrl(self, ID_cloudDuration, "1", (0,0), (40, 20))
        EVT_TEXT(self, ID_cloudDuration, self.onCloudDuration)
        self.cloudDurationLabel = wxStaticText(self, -1, "cloud dur", (0, 0))
                
        self.cloudSequenceNameCtrl = wxTextCtrl(self, ID_cloudSequenceName, "", (0,0), (80, 20))
        self.cloudSequenceNameLabel = wxStaticText(self, -1, "sequence name", (0, 0))

        # input parameters
        self.waterLevelCtrl = wxTextCtrl(self, ID_waterLevel, "0.5", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_waterLevel, self.onTWSparameterCtrl)
        self.waterLevelLabel = wxStaticText(self, -1, "Water level", (0, 0))

        self.waterSpeedCtrl = wxTextCtrl(self, ID_waterSpeed, "0.5", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_waterSpeed, self.onTWSparameterCtrl)
        self.waterSpeedLabel = wxStaticText(self, -1, "Water speed", (0, 0))

        self.waterDirectionCtrl = wxTextCtrl(self, ID_waterDirection, "1", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_waterDirection, self.onTWSparameterCtrl)
        self.waterDirectionLabel = wxStaticText(self, -1, "Water direction", (0, 0))

        self.moonPhaseCtrl = wxTextCtrl(self, ID_moonPhase, "1", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_moonPhase, self.onMoonPhaseCtrl)
        self.moonPhaseLabel = wxStaticText(self, -1, "Moon Phase", (0, 0))

        self.lightIntensityCtrl = wxTextCtrl(self, ID_lightIntensity, "1", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_lightIntensity, self.onLightParameterCtrl)
        self.lightIntensityLabel = wxStaticText(self, -1, "Light Intensity", (0, 0))

        self.lightAverageCtrl = wxTextCtrl(self, ID_lightAverage, "1", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_lightAverage, self.onLightParameterCtrl)
        self.lightAverageLabel = wxStaticText(self, -1, "Light Average", (0, 0))

        self.temperatureCtrl = wxTextCtrl(self, ID_temperature, "1", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_temperature, self.onTemperatureParameterCtrl)
        self.temperatureLabel = wxStaticText(self, -1, "Temperature", (0, 0))

        self.temperatureAverageCtrl = wxTextCtrl(self, ID_temperatureAverage, "1", (0, 0), (60, 20))
        EVT_TEXT_ENTER(self, ID_temperatureAverage, self.onTemperatureParameterCtrl)
        self.temperatureAverageLabel = wxStaticText(self, -1, "Temp Average", (0, 0))
        
        # temporary
        self.beadSizeCtrl = wxTextCtrl(self, ID_beadSize, "", (0, 0), (40, 20) )
        EVT_TEXT_ENTER(self, ID_beadSize, self.onTidalBeadSize)
        self.beadSizeLabel = wxStaticText(self, -1, "beadSize", (0, 0))

        self.densityCtrl = wxTextCtrl(self, ID_density, "", (0, 0), (40, 20) )
        EVT_TEXT_ENTER(self, ID_density, self.onTidalDensity)
        self.densityLabel = wxStaticText(self, -1, "density", (0, 0))

        self.decayCtrl = wxTextCtrl(self, ID_decay, "", (0, 0), (40, 20) )
        EVT_TEXT_ENTER(self, ID_decay, self.onTidalDecay)
        self.decayLabel = wxStaticText(self, -1, "decay", (0, 0))

        self.brightnessCtrl = wxTextCtrl(self, ID_brightness, "", (0, 0), (40, 20) )
        EVT_TEXT_ENTER(self, ID_brightness, self.onTidalBrightness)
        self.brightnessLabel = wxStaticText(self, -1, "brightness", (0, 0))

        self.pitchSpreadCtrl = wxTextCtrl(self, ID_pitchSpread, "", (0, 0), (40, 20) )
        EVT_TEXT_ENTER(self, ID_pitchSpread, self.onTidalPitchSpread)
        self.pitchSpreadLabel = wxStaticText(self, -1, "pitchSpread", (0, 0))

        self.deltaNormCtrl = wxTextCtrl(self, ID_deltaNorm, "", (0, 0), (40, 20) )
        EVT_TEXT_ENTER(self, ID_deltaNorm, self.onTidalDeltaNorm)
        self.deltaNormLabel = wxStaticText(self, -1, "deltaNorm", (0, 0))

        self.deltaVariationCtrl = wxTextCtrl(self, ID_deltaVariation, "", (0, 0), (40, 20) )
        EVT_TEXT_ENTER(self, ID_deltaVariation, self.onTidalDeltaVariation)
        self.deltaVariationLabel = wxStaticText(self, -1, "deltaVariation", (0, 0))
        # to here

        # buttons
        #self.voiceGroupStartCtrl = wxButton(self, ID_VoiceGroupStart, "voice group start", (0, 0))
        #EVT_BUTTON(self, ID_VoiceGroupStart, self.onVoiceGroupStart)
        
        #self.voiceGroupStopCtrl = wxButton(self, ID_VoiceGroupStop, "voice group stop", (0, 0))
        #EVT_BUTTON(self, ID_VoiceGroupStop, self.onVoiceGroupStop)

        self.listBusChanCtrl = wxButton(self, ID_ListBusChan, "list bus channels", (0, 0))
        EVT_BUTTON(self, ID_ListBusChan, self.onListBusChannels)

        self.markovStart1Ctrl = wxButton(self, ID_MARKOVSTART1, "markov voice 1", (0, 0))
        EVT_BUTTON(self, ID_MARKOVSTART1, self.onMarkovStart)
        
        self.markovStart2Ctrl = wxButton(self, ID_MARKOVSTART2, "markov voice 2", (0, 0))
        EVT_BUTTON(self, ID_MARKOVSTART2, self.onMarkovStart)

        self.markovStart3Ctrl = wxButton(self, ID_MARKOVSTART3, "markov voice 3", (0, 0))
        EVT_BUTTON(self, ID_MARKOVSTART3, self.onMarkovStart)

        self.markovStop1Ctrl = wxButton(self, ID_MARKOVSTOP1, "markov stop", (0, 0))
        EVT_BUTTON(self, ID_MARKOVSTOP1, self.onMarkovStop)

        self.markovStop2Ctrl = wxButton(self, ID_MARKOVSTOP2, "markov stop 2", (0, 0))
        EVT_BUTTON(self, ID_MARKOVSTOP2, self.onMarkovStop)

        self.markovStop3Ctrl = wxButton(self, ID_MARKOVSTOP3, "markov stop 3", (0, 0))
        EVT_BUTTON(self, ID_MARKOVSTOP3, self.onMarkovStop)
        
        self.noiseStartCtrl = wxButton(self, ID_NOISESTART, "noise start", (0, 0))
        EVT_BUTTON(self, ID_NOISESTART, self.onNoiseStart)

        self.noiseStopCtrl = wxButton(self, ID_NOISESTOP, "noise stop", (0, 0))
        EVT_BUTTON(self, ID_NOISESTOP, self.onNoiseStop)

        self.chorale1StartCtrl = wxButton(self, ID_Chorale1Start, "chorale1 start", (0, 0))
        EVT_BUTTON(self, ID_Chorale1Start, self.onChoraleStart)

        self.chorale2StartCtrl = wxButton(self, ID_Chorale2Start, "chorale2 start", (0, 0))
        EVT_BUTTON(self, ID_Chorale2Start, self.onChoraleStart)

        self.chorale3StartCtrl = wxButton(self, ID_Chorale3Start, "chorale3 start", (0, 0))
        EVT_BUTTON(self, ID_Chorale3Start, self.onChoraleStart)

        self.chorale4StartCtrl = wxButton(self, ID_Chorale4Start, "chorale4 start", (0, 0))
        EVT_BUTTON(self, ID_Chorale4Start, self.onChoraleStart)

        self.chorale5StartCtrl = wxButton(self, ID_Chorale5Start, "chorale5 start", (0, 0))
        EVT_BUTTON(self, ID_Chorale5Start, self.onChoraleStart)

        self.chorale1StopCtrl = wxButton(self, ID_Chorale1Stop, "chorale stop 1", (0, 0))
        EVT_BUTTON(self, ID_Chorale1Stop, self.onChoraleStop)
              
        self.chorale2StopCtrl = wxButton(self, ID_Chorale2Stop, "chorale stop 2", (0, 0))
        EVT_BUTTON(self, ID_Chorale2Stop, self.onChoraleStop)

        self.chorale3StopCtrl = wxButton(self, ID_Chorale3Stop, "chorale stop 3", (0, 0))
        EVT_BUTTON(self, ID_Chorale3Stop, self.onChoraleStop)

        self.chorale4StopCtrl = wxButton(self, ID_Chorale4Stop, "chorale stop 4", (0, 0))
        EVT_BUTTON(self, ID_Chorale4Stop, self.onChoraleStop)

        self.chorale5StopCtrl = wxButton(self, ID_Chorale5Stop, "chorale stop 5", (0, 0))
        EVT_BUTTON(self, ID_Chorale5Stop, self.onChoraleStop)

        self.cloudPlayCtrl = wxButton(self, ID_cloudPlay, "cloudPlay", (0, 0))
        EVT_BUTTON(self, ID_cloudPlay, self.onCloudPlay)
        
        self.cloudSequencePlayCtrl = wxButton(self, ID_cloudSequencePlay, "cloudSeqPlay", (0, 0))
        EVT_BUTTON(self, ID_cloudSequencePlay, self.onCloudSequencePlay)

        self.cloudSequenceStopCtrl = wxButton(self, ID_cloudSequenceStop, "cloudSeqStop", (0, 0))
        EVT_BUTTON(self, ID_cloudSequenceStop, self.onCloudSequenceStop)

        self.cloudSequenceSaveCtrl = wxButton(self, ID_cloudSequenceSave, "cloudSeqSave", (0, 0))
        EVT_BUTTON(self, ID_cloudSequenceSave, self.onCloudSequenceSave)

        self.cloudSequenceRecallCtrl = wxButton(self, ID_cloudSequenceRecall, "cloudSeqRecall", (0, 0))
        EVT_BUTTON(self, ID_cloudSequenceRecall, self.onCloudSequenceRecall)

        self.randsampleStartCtrl = wxButton(self, ID_randsampleStart, "randsampleStart", (0, 0))
        EVT_BUTTON(self, ID_randsampleStart, self.onRandsample)

        self.randsampleStopCtrl = wxButton(self, ID_randsampleStop, "randsampleStop", (0, 0))
        EVT_BUTTON(self, ID_randsampleStop, self.onRandsample)

        self.applicationIdleCtrl = wxButton(self, ID_applicationIdle, "Idle", (0, 0))
        EVT_BUTTON(self, ID_applicationIdle, self.onApplicationIdle)
        self.applicationActiveCtrl = wxButton(self, ID_applicationActive, "Active", (0, 0))
        EVT_BUTTON(self, ID_applicationActive, self.onApplicationIdle)


        # label
        # markovSettingsLabel = wxStaticText(self, -1, "markov chain settings", (0, 0))
        self.markovOrderLabel = wxStaticText(self, -1, "markov order", (0, 0))

        # choice list
        typelist = ['interval', 'pitch']
        self.markovTypeCtrl = wxComboBox(self, ID_MARKOVTYPE, 'interval', (0, 0), wxDefaultSize, choices=typelist)

        presetlist = ['no preset']
        self.cloudPresetMenuCtrl = wxComboBox(self, ID_cloudPresetMenu, 'no preset', (0, 0), (100,20), choices=presetlist)
        EVT_COMBOBOX(self, ID_cloudPresetMenu, self.onCloudPresetMenu)
        self.cloudPresetMenuLabel = wxStaticText(self, -1, "cloud preset", (0, 0))

        wavelist = ['no wave']
        self.cloudWave1Ctrl = wxComboBox(self, ID_cloudWave1, 'no wave', (0, 0), (100,20), choices=wavelist)
        EVT_COMBOBOX(self, ID_cloudWave1, self.onCloudWave)
        self.cloudWave2Ctrl = wxComboBox(self, ID_cloudWave2, 'no wave', (0, 0), (100,20), choices=wavelist)
        EVT_COMBOBOX(self, ID_cloudWave2, self.onCloudWave)
        self.cloudWave3Ctrl = wxComboBox(self, ID_cloudWave3, 'no wave', (0, 0), (100,20), choices=wavelist)
        EVT_COMBOBOX(self, ID_cloudWave3, self.onCloudWave)
        self.cloudWave4Ctrl = wxComboBox(self, ID_cloudWave4, 'no wave', (0, 0), (100,20), choices=wavelist)
        EVT_COMBOBOX(self, ID_cloudWave4, self.onCloudWave)
        self.cloudWaveLabel = wxStaticText(self, -1, "cloud waves 1 to 4", (0, 0))

        instrumentlist = ['Sviolin', 'Ssynth', 'fofVoice', 'fofZyne', 'Vib', 'Marimba', 'SinFM', 'Fof1', 'Mflute', 'Mchoir', 'Mboys', 'Mstrings', '---' ]
        self.choraleInstrVoice1Ctrl = wxComboBox(self, ID_ChoraleInstrVoice1, 'fofVoice', (0, 0), (100,20), choices=instrumentlist)
        EVT_COMBOBOX(self, ID_ChoraleInstrVoice1, self.onChoraleInstr)
        self.choraleInstrVoice2Ctrl = wxComboBox(self, ID_ChoraleInstrVoice2, 'fofVoice', (0, 0), (100,20), choices=instrumentlist)
        EVT_COMBOBOX(self, ID_ChoraleInstrVoice2, self.onChoraleInstr)
        self.choraleInstrVoice3Ctrl = wxComboBox(self, ID_ChoraleInstrVoice3, 'fofVoice', (0, 0), (100,20), choices=instrumentlist)
        EVT_COMBOBOX(self, ID_ChoraleInstrVoice3, self.onChoraleInstr)
        self.choraleInstrVoice4Ctrl = wxComboBox(self, ID_ChoraleInstrVoice4, 'fofVoice', (0, 0), (100,20), choices=instrumentlist)
        EVT_COMBOBOX(self, ID_ChoraleInstrVoice4, self.onChoraleInstr)
        self.choraleInstrVoice5Ctrl = wxComboBox(self, ID_ChoraleInstrVoice5, 'fofVoice', (0, 0), (100,20), choices=instrumentlist)
        EVT_COMBOBOX(self, ID_ChoraleInstrVoice5, self.onChoraleInstr)

        # spin ctrl
        self.markovOrderCtrl = wxSpinCtrl(self, ID_MARKOVORDER, "1", (0, 0), (-1, -1), wxSP_ARROW_KEYS, 0, 3, 1, ""  )
        EVT_SPINCTRL(self, ID_MARKOVORDER, self.onMarkovOrder)

        self.audienceSensorCtrl = wxSpinCtrl(self, ID_audienceSensor, "0", (0, 0), (-1, -1), wxSP_ARROW_KEYS, 0, 1, 1, ""  )
        EVT_SPINCTRL(self, ID_audienceSensor, self.onAudienceSensor)

        self.voiceGroupStartNumCtrl = wxSpinCtrl(self, ID_VoiceGroupStartNum, "1", (0, 0), (-1, -1), wxSP_ARROW_KEYS, 0, 11, 1, ""  )

        #self.voiceGroupControlNumCtrl = wxSpinCtrl(self, ID_VoiceGroupControlNum, "1", (0, 0), (-1, -1), wxSP_ARROW_KEYS, 0, 3, 1, ""  )

        # slider
        self.masterLevelCtrl = wxSlider(self, ID_MasterLevel, 50, 0, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_MasterLevel, self.onMasterLevel )
        self.masterLevelLabel = wxStaticText(self, -1, "Master Level", (0, 0))

        self.voiceGroupReverbSendCtrl = wxSlider(self, ID_VoiceGroupReverbSend, 20, 0, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_VoiceGroupReverbSend, self.onVoiceGroupReverbSend )
        self.voiceGroupReverbSendLabel = wxStaticText(self, -1, "VoiceGroup reverb send", (0, 0))

        self.voiceGroupLevelCtrl = wxSlider(self, ID_VoiceGroupLevel, 100, 0, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_VoiceGroupLevel, self.onVoiceGroupLevel )
        self.voiceGroupLevelLabel = wxStaticText(self, -1, "VoiceGroup level", (0, 0))

        #self.voiceGroupPitchCtrl = wxSlider(self, ID_VoiceGroupPitch, 100, 0, 200, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        #EVT_SLIDER(self, ID_VoiceGroupPitch, self.onVoiceGroupPitch )
        #self.voiceGroupPitchLabel = wxStaticText(self, -1, "VoiceGroup pitch", (0, 0))

        #self.filterBwCtrl = wxSlider(self, ID_FilterBw, 50, 2, 70, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        #EVT_SLIDER(self, ID_FilterBw, self.onTwsFilterBw )
        #self.filterBwLabel = wxStaticText(self, -1, "Filter Bw", (0, 0))

        #self.filterBaseFreqCtrl = wxSlider(self, ID_FilterBaseFreq, 440, 150, 1000, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        #EVT_SLIDER(self, ID_FilterBaseFreq, self.onTwsFilterBaseFreq )
        #self.filterBaseFreqLabel = wxStaticText(self, -1, "Filter Base", (0, 0))

        #self.glissRangeCtrl = wxSlider(self, ID_GlissRange, 10, 0, 30, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        #EVT_SLIDER(self, ID_GlissRange, self.onTwsGlissRange )
        #self.glissRangeLabel = wxStaticText(self, -1, "Gliss Range", (0, 0))

        #self.glissSpeedCtrl = wxSlider(self, ID_GlissSpeed, 15, -100, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        #EVT_SLIDER(self, ID_GlissSpeed, self.onTwsGlissSpeed )
        #self.glissSpeedLabel = wxStaticText(self, -1, "Gliss Speed", (0, 0))

        self.noiseVarianceCtrl = wxSlider(self, ID_NoiseVariance, 0, 0, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_NoiseVariance, self.onTwsNoiseVariance )
        self.noiseVarianceLabel = wxStaticText(self, -1, "NoiseVariance", (0, 0))

        self.noiseFreqCtrl = wxSlider(self, ID_NoiseFreq, 20000, 900, 40000, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_NoiseFreq, self.onTwsNoiseFreq )
        self.noiseFreqLabel = wxStaticText(self, -1, "NoiseFreq", (0, 0))

        self.cloudTranspScaleCtrl = wxSlider(self, ID_cloudTranspScale, 100, 0, 400, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_cloudTranspScale, self.onCloudTranspScale )
        self.cloudTranspScaleLabel = wxStaticText(self, -1, "transpScale", (0, 0))

        self.cloudRateScaleCtrl = wxSlider(self, ID_cloudRateScale, 100, 0, 400, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_cloudRateScale, self.onCloudRateScale )
        self.cloudRateScaleLabel = wxStaticText(self, -1, "rateScale", (0, 0))

        self.cloudTurbulenceCtrl = wxSlider(self, ID_cloudTurbulence, 100, 0, 200, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )
        EVT_SLIDER(self, ID_cloudTurbulence, self.onCloudTurbulence )
        self.cloudTurbulenceLabel = wxStaticText(self, -1, "Turbulence", (0, 0))

        self.cloudTransparencyCtrl = wxSlider(self, ID_cloudTransparency, 0, -100, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )        
        EVT_SLIDER(self, ID_cloudTransparency, self.onCloudTransparency )
        self.cloudTransparencyLabel = wxStaticText(self, -1, "Transparency", (0, 0))

        self.cloudReverbCtrl = wxSlider(self, ID_cloudReverb, 0, 0, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )        
        EVT_SLIDER(self, ID_cloudReverb, self.onCloudReverb )
        self.cloudReverbLabel = wxStaticText(self, -1, "Reverb", (0, 0))

        self.cloudDelayCtrl = wxSlider(self, ID_cloudDelay, 0, 0, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )        
        EVT_SLIDER(self, ID_cloudDelay, self.onCloudDelay )
        self.cloudDelayLabel = wxStaticText(self, -1, "Delay", (0, 0))

        self.cloudWidthCtrl = wxSlider(self, ID_cloudWidth, 0, 0, 100, (0, 0), (100,30), wxSL_HORIZONTAL | wxSL_LABELS )        
        EVT_SLIDER(self, ID_cloudWidth, self.onCloudWidth )
        self.cloudWidthLabel = wxStaticText(self, -1, "St.width", (0, 0))

        # list box
        self.cloudSequenceCtrl = wxEditableListBox(self, ID_cloudSequence, "cloud sequence", (0,0), size=(325, 350))
        # check boxes
        self.recordEnableRuleChoraleIntervalSeries = wxCheckBox(self, ID_RecordEnableRuleChoraleIntervalSeries, "record interval series", (0,0))
        EVT_CHECKBOX(self, ID_RecordEnableRuleChoraleIntervalSeries, self.onRecordEnableRuleChoraleIntervalSeries)
        # ID_RecordEnableRuleChoraleIntervalSeries


        # make a Sizer to hold widgets
        siz1vgap = 10
        siz1hgap = 10
        sizer1 = wxGridBagSizer(siz1vgap, siz1hgap)
        sizer1.SetEmptyCellSize((7,7))


        # add the widgets to the Sizer

        # first column
        sizer1.Add(self.csoundEventLabel, (1,1))
        sizer1.Add(self.csoundEventCtrl, (2,1))
        sizer1.Add(self.tempoBpmLabel, (3,1))
        sizer1.Add(self.tempoBpmCtrl, (4,1))
        sizer1.Add(self.masterLevelLabel, (5,1))  
        sizer1.Add(self.masterLevelCtrl, (6,1))
        sizer1.Add(self.randsampleStartCtrl, (8,1))
        sizer1.Add(self.randsampleStopCtrl, (9,1))

        sizer1.Add(self.audienceSensorCtrl, (11,1))
        sizer1.Add(self.listBusChanCtrl, (12,1))
        sizer1.Add(self.voiceGroupStartNumCtrl, (13,1))
        sizer1.Add(self.voiceGroupReverbSendLabel, (14,1))
        sizer1.Add(self.voiceGroupReverbSendCtrl, (15,1))                
        sizer1.Add(self.voiceGroupLevelLabel, (16,1))
        sizer1.Add(self.voiceGroupLevelCtrl, (17,1))
                        
        sizer1.Add(self.applicationIdleCtrl, (18,1))
        sizer1.Add(self.applicationActiveCtrl, (19,1))

        # second column
        sizer1.Add(self.waterLevelLabel, (1,2))                
        sizer1.Add(self.waterSpeedLabel, (2,2))
        sizer1.Add(self.waterDirectionLabel, (3,2))                
        sizer1.Add(self.moonPhaseLabel, (4,2))                
        sizer1.Add(self.lightIntensityLabel, (5,2))                
        sizer1.Add(self.lightAverageLabel, (6,2))                
        sizer1.Add(self.temperatureLabel, (7,2))                
        sizer1.Add(self.temperatureAverageLabel, (8,2))                

        # third column
        sizer1.Add(self.waterLevelCtrl, (1,3))   
        sizer1.Add(self.waterSpeedCtrl, (2,3))   
        sizer1.Add(self.waterDirectionCtrl, (3,3))   
        sizer1.Add(self.moonPhaseCtrl, (4,3))                
        sizer1.Add(self.lightIntensityCtrl, (5,3))
        sizer1.Add(self.lightAverageCtrl, (6,3))                
        sizer1.Add(self.temperatureCtrl, (7,3))                
        sizer1.Add(self.temperatureAverageCtrl, (8,3))

        # fourth column
        # sizer1.Add(markovSettingsLabel, (1,4))
        sizer1.Add(self.markovStart1Ctrl, (1,4))
        sizer1.Add(self.markovStart2Ctrl, (2,4))
        sizer1.Add(self.markovStart3Ctrl, (3,4))
        sizer1.Add(self.markovTypeCtrl, (4,4))
        sizer1.Add(self.markovOrderLabel, (6,4))
        sizer1.Add(self.markovOrderCtrl, (7,4))

        sizer1.Add(self.markovVoiceRangeLabel, (8,4))
        sizer1.Add(self.markovOutOfRangeScoreLabel, (9,4))
        sizer1.Add(self.markovEventSignificanceScoreLabel, (10,4))
        sizer1.Add(self.markovIndexFollowScoreLabel, (11,4))
        sizer1.Add(self.markovHarmonicScoreLabel, (12,4))
        sizer1.Add(self.markovHarmonicSetLabel, (13,4))
        # fifth column
        sizer1.Add(self.markovStop1Ctrl, (1,5))
        sizer1.Add(self.markovStop2Ctrl, (2,5))
        sizer1.Add(self.markovStop3Ctrl, (3,5))
        sizer1.Add(self.importSongLabel, (4,5))
        sizer1.Add(self.importSongCtrl, (5,5))
        sizer1.Add(self.rewriteEventSignificanceLabel, (6,5))
        sizer1.Add(self.rewriteEventSignificanceCtrl, (7,5))
        sizer1.Add(self.markovVoiceRangeCtrl, (8,5))
        sizer1.Add(self.markovOutOfRangeScoreCtrl, (9,5))
        sizer1.Add(self.markovEventSignificanceScoreCtrl, (10,5))
        sizer1.Add(self.markovIndexFollowScoreCtrl, (11,5))
        sizer1.Add(self.markovHarmonicScoreCtrl, (12,5))
        sizer1.Add(self.markovHarmonicSetCtrl, (13,5))
        # hide unused controls
        sizer1.Show(self.markovStart1Ctrl, 0)
        sizer1.Show(self.markovStart2Ctrl, 0)
        sizer1.Show(self.markovStart3Ctrl, 0)
        sizer1.Show(self.markovTypeCtrl, 0)
        sizer1.Show(self.markovOrderLabel, 0)
        sizer1.Show(self.markovOrderCtrl, 0)
        sizer1.Show(self.markovVoiceRangeLabel, 0)
        sizer1.Show(self.markovOutOfRangeScoreLabel, 0)
        sizer1.Show(self.markovEventSignificanceScoreLabel, 0)
        sizer1.Show(self.markovIndexFollowScoreLabel, 0)
        sizer1.Show(self.markovHarmonicScoreLabel, 0)
        sizer1.Show(self.markovHarmonicSetLabel, 0)
        sizer1.Show(self.markovStop1Ctrl, 0)
        sizer1.Show(self.markovStop2Ctrl, 0)
        sizer1.Show(self.markovStop3Ctrl, 0)
        sizer1.Show(self.importSongLabel, 0)
        sizer1.Show(self.importSongCtrl, 0)
        sizer1.Show(self.rewriteEventSignificanceLabel, 0)
        sizer1.Show(self.rewriteEventSignificanceCtrl, 0)
        sizer1.Show(self.markovVoiceRangeCtrl, 0)
        sizer1.Show(self.markovOutOfRangeScoreCtrl, 0)
        sizer1.Show(self.markovEventSignificanceScoreCtrl, 0)
        sizer1.Show(self.markovIndexFollowScoreCtrl, 0)
        sizer1.Show(self.markovHarmonicScoreCtrl, 0)
        sizer1.Show(self.markovHarmonicSetCtrl, 0)

        # sixth column
        sizer1.Add(self.noiseStartCtrl, (1,6))
        sizer1.Add(self.noiseStopCtrl, (2,6))
        sizer1.Add(self.beadSizeLabel, (6,6))
        sizer1.Add(self.densityLabel, (7,6))
        sizer1.Add(self.decayLabel, (8,6))
        sizer1.Add(self.brightnessLabel, (9,6))
        sizer1.Add(self.pitchSpreadLabel, (10,6))
        sizer1.Add(self.deltaNormLabel, (11,6))
        sizer1.Add(self.deltaVariationLabel, (12,6))        
        #sizer1.Add(self.filterBwLabel, (13,6))        
        #sizer1.Add(self.filterBaseFreqLabel, (14,6))        
        #sizer1.Add(self.glissSpeedLabel, (15,6))        
        #sizer1.Add(self.glissRangeLabel, (16,6))        
        sizer1.Add(self.noiseVarianceLabel, (13,6))        
        sizer1.Add(self.noiseFreqLabel, (14,6))        

        # seventh column
        sizer1.Add(self.beadSizeCtrl, (6,7))
        sizer1.Add(self.densityCtrl, (7,7))
        sizer1.Add(self.decayCtrl, (8,7))
        sizer1.Add(self.brightnessCtrl, (9,7))
        sizer1.Add(self.pitchSpreadCtrl, (10,7))
        sizer1.Add(self.deltaNormCtrl, (11,7))
        sizer1.Add(self.deltaVariationCtrl, (12,7))
        #sizer1.Add(self.filterBwCtrl, (13,7))
        #sizer1.Add(self.filterBaseFreqCtrl, (14,7))
        #sizer1.Add(self.glissSpeedCtrl, (15,7))
        #sizer1.Add(self.glissRangeCtrl, (16,7))
        sizer1.Add(self.noiseVarianceCtrl, (13,7))
        sizer1.Add(self.noiseFreqCtrl, (14,7))

        # hide unused controls
        sizer1.Show(self.beadSizeLabel, 0)
        sizer1.Show(self.densityLabel, 0)
        sizer1.Show(self.decayLabel, 0)
        sizer1.Show(self.brightnessLabel, 0)
        sizer1.Show(self.pitchSpreadLabel, 0)
        sizer1.Show(self.deltaNormLabel, 0)
        sizer1.Show(self.deltaVariationLabel, 0)
        sizer1.Show(self.noiseVarianceLabel, 0)
        sizer1.Show(self.noiseFreqLabel, 0) 
        sizer1.Show(self.beadSizeCtrl, 0)
        sizer1.Show(self.densityCtrl, 0)
        sizer1.Show(self.decayCtrl, 0)
        sizer1.Show(self.brightnessCtrl, 0)
        sizer1.Show(self.pitchSpreadCtrl, 0)
        sizer1.Show(self.deltaNormCtrl, 0)
        sizer1.Show(self.deltaVariationCtrl, 0)
        sizer1.Show(self.noiseVarianceCtrl, 0)
        sizer1.Show(self.noiseFreqCtrl, 0) 


        # eighth column 
        sizer1.Add(self.chorale1StartCtrl, (1,8))
        sizer1.Add(self.chorale2StartCtrl, (2,8))
        sizer1.Add(self.chorale3StartCtrl, (3,8))
        sizer1.Add(self.chorale4StartCtrl, (4,8))
        sizer1.Add(self.chorale5StartCtrl, (5,8))
        sizer1.Add(self.ruleChoraleIntervalSeriesLabel, (7,8))
        sizer1.Add(self.ruleChoraleVoiceRangeLabel, (8,8))
        sizer1.Add(self.ruleChoraleHarmonicIntervalSetLabel, (9,8))
        sizer1.Add(self.ruleChoraleHarmonicScoreWeightLabel, (10,8))
        sizer1.Add(self.ruleChoraleMutationTypeScoresLabel, (11,8))
        sizer1.Add(self.ruleChoraleChangeMutationTypeScoreLabel, (12,8))
        #ninth column
        sizer1.Add(self.chorale1StopCtrl, (1,9))
        sizer1.Add(self.chorale2StopCtrl, (2,9))
        sizer1.Add(self.chorale3StopCtrl, (3,9))
        sizer1.Add(self.chorale4StopCtrl, (4,9))
        sizer1.Add(self.chorale5StopCtrl, (5,9))
        sizer1.Add(self.recordEnableRuleChoraleIntervalSeries, (6,9))
        sizer1.Add(self.ruleChoraleIntervalSeriesCtrl, (7,9))
        sizer1.Add(self.ruleChoraleVoiceRangeCtrl, (8,9))
        sizer1.Add(self.ruleChoraleHarmonicIntervalSetCtrl, (9,9))
        sizer1.Add(self.ruleChoraleHarmonicScoreWeightCtrl, (10,9))
        sizer1.Add(self.ruleChoraleMutationTypeScoresCtrl, (11,9))
        sizer1.Add(self.ruleChoraleChangeMutationTypeScoreCtrl, (12,9))
        sizer1.Add(self.choraleInstrVoice1Ctrl, (16,9))
        sizer1.Add(self.choraleInstrVoice2Ctrl, (17,9))
        sizer1.Add(self.choraleInstrVoice3Ctrl, (18,9))
        sizer1.Add(self.choraleInstrVoice4Ctrl, (19,9))
        sizer1.Add(self.choraleInstrVoice5Ctrl, (20,9))
        # hide unused controls
        sizer1.Show(self.recordEnableRuleChoraleIntervalSeries, 0)
        #sizer1.Show(self.ruleChoraleHarmonicIntervalSetCtrl, 0)
        #sizer1.Show(self.ruleChoraleHarmonicScoreWeightCtrl, 0)
        #sizer1.Show(self.ruleChoraleMutationTypeScoresCtrl, 0)
        #sizer1.Show(self.ruleChoraleChangeMutationTypeScoreCtrl, 0)
        #sizer1.Show(self.ruleChoraleHarmonicIntervalSetLabel, 0)
        #sizer1.Show(self.ruleChoraleHarmonicScoreWeightLabel, 0)
        #sizer1.Show(self.ruleChoraleMutationTypeScoresLabel, 0)
        #sizer1.Show(self.ruleChoraleChangeMutationTypeScoreLabel, 0)

        # tenth column

        # 11th column
        sizer1.Add(self.cloudDurationLabel, (2,11))
        sizer1.Add(self.cloudTranspScaleLabel, (3,11))
        sizer1.Add(self.cloudRateScaleLabel, (4,11))
        sizer1.Add(self.cloudTurbulenceLabel, (5,11))
        sizer1.Add(self.cloudTransparencyLabel, (6,11))
        sizer1.Add(self.cloudWidthLabel, (7,11))
        sizer1.Add(self.cloudReverbLabel, (8,11))
        sizer1.Add(self.cloudDelayLabel, (9,11))
        sizer1.Add(self.cloudPresetMenuLabel, (10,11))
        sizer1.Add(self.cloudSequencePlayCtrl, (11,11))
        sizer1.Add(self.cloudSequenceNameLabel, (12,11))
        sizer1.Add(self.cloudSequenceRecallCtrl, (13,11))
        sizer1.Add(self.cloudWaveLabel, (14,11), (1,2))
        sizer1.Add(self.cloudWave1Ctrl, (15,11))
        sizer1.Add(self.cloudWave3Ctrl, (16,11))
        sizer1.Add(self.cloudSequenceCtrl, (17,11), (6,2))
        # 12th column
        sizer1.Add(self.cloudPlayCtrl, (1,12))
        sizer1.Add(self.cloudDurationCtrl, (2,12))
        sizer1.Add(self.cloudTranspScaleCtrl, (3,12))
        sizer1.Add(self.cloudRateScaleCtrl, (4,12))
        sizer1.Add(self.cloudTurbulenceCtrl, (5,12))
        sizer1.Add(self.cloudTransparencyCtrl, (6,12))
        sizer1.Add(self.cloudWidthCtrl, (7,12))
        sizer1.Add(self.cloudReverbCtrl, (8,12))
        sizer1.Add(self.cloudDelayCtrl, (9,12))
        sizer1.Add(self.cloudPresetMenuCtrl, (10,12))
        sizer1.Add(self.cloudSequenceStopCtrl, (11,12))
        sizer1.Add(self.cloudSequenceNameCtrl, (12,12))
        sizer1.Add(self.cloudSequenceSaveCtrl, (13,12))
        sizer1.Add(self.cloudWave2Ctrl, (15,12))
        sizer1.Add(self.cloudWave4Ctrl, (16,12))
        # right column spacer
        sizer1.Add((0,0), (18,13))
                
        # set the size of the parent window1
        # to fit the space needed for the sizer
        sizer1.SetSizeHints(parent)
        self.SetSizer(sizer1)
        self.SetAutoLayout(1)
        self.Layout()                        
            
    # methods to be called from the GUI

    #def onCloseWindow(self, event):
    #    print 'GUI closing'
    #    app.keepGoing = False

    #def onVoiceGroupStart(self, event):
    #    '''
    #    This method is called when the "voice group start" button is pressed.
    # 
    #    @param self The object pointer.
    #    @param event The event generated when the "voice group start" button is pressed.
    #    '''
    #    self.eventCaller.makeVoiceGroup(1, self.voiceGroupStartNumCtrl.GetValue(), self.voiceGroupLevelCtrl.GetValue()*0.01)
    #    # get values for voice group and initialize
    #    print 'voice group level set to ', self.voiceGroupLevelCtrl.GetValue()


    #def onVoiceGroupStop(self, event):
    ## This method is called when the "voice group stop" button is pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "voice group stop" button is pressed.
    #
    #    self.eventCaller.makeVoiceGroup(0, self.voiceGroupStartNumCtrl.GetValue())


    ## This method is used for testing the functions that should respond to a change in the audience sensor input
    #
    #  @param self The object pointer.
    #  @param event The event generated when the audience sensor spin ctrl is used
    #
    def onAudienceSensor(self, event):
        print 'audience sensor test from gui, value:', event.GetInt()
        self.eventCaller.setSensorData('audience', event.GetInt())

    ## This method is used for setting the application in an idle or active state, controlling master volume changes (idle = low volume always)
    #  The method is called when either the Idle or Active gui buttons are used
    #
    #  @param self The object pointer.
    #  @param event The event generated when the audience sensor spin ctrl is used
    #
    def onApplicationIdle(self, event):
        if event.GetEventObject().GetId() == ID_applicationIdle:
            self.eventCaller.setApplicationIdleState('idle')
        if event.GetEventObject().GetId() == ID_applicationActive:
            self.eventCaller.setApplicationIdleState('active')


    ## This method is called when the "list bus channels" button is pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "list bus channels" button is pressed.
    #
    def onListBusChannels(self, event):
        # list the bus channels between python and csound
        self.eventCaller.listCsoundBusChannels()
         

    ## This method is called when the the "VoiceGroup pitch" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "VoiceGroup pitch" slider is changed.
    #
    #def onVoiceGroupPitch(self, event):
    #    # send control signal to selected voice group
    #    self.eventCaller.sendControlToCsound("pitchBend", event.GetInt()*0.01, self.voiceGroupControlNumCtrl.GetValue())


    ## This method is called when the the "VoiceGroup reverb send" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "VoiceGroup reverb send" slider is changed.
    #
    def onVoiceGroupReverbSend(self, event):
        # send control signal to selected voice group
        self.eventCaller.sendControlToCsound("ReverbSend", event.GetInt()*0.01, self.voiceGroupStartNumCtrl.GetValue())


    ## This method is called when the the "VoiceGroup level" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "VoiceGroup level" slider is changed.
    #
    def onVoiceGroupLevel(self, event):
        # send control signal to selected voice group
        self.eventCaller.sendControlToCsound("Level", event.GetInt()*0.01, self.voiceGroupStartNumCtrl.GetValue())


    ## This method is called when the the "Master Level" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "Master Level" slider is changed.
    #
    def onMasterLevel(self, event):
        self.eventCaller.sendControlToCsound("MasterLevel", event.GetInt()*0.01)


    ## Update the Master Level gui control with a new value
    #
    #  @param self The object pointer.
    #  @param value The value to set the control to
    #
    def updateMasterLevel(self, value):
        self.masterLevelCtrl.SetValue(value*100)

    ## This method is called when the "markov voice 1" button is pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "markov voice 1" button is pressed.
    #
    def onMarkovStart(self, event):

        # Retrieves the ID of the button that was pushed, 
        eventID = event.GetEventObject().GetId()

        if (eventID == ID_MARKOVSTART1):
            # start markov process
            self.eventCaller.startTimedMarkov(0, voice=0, paramType=self.markovTypeCtrl.GetValue())
        if (eventID == ID_MARKOVSTART2):
            # start additional voice of markov process
            self.eventCaller.startTimedMarkov2(0, voice=1, paramType=self.markovTypeCtrl.GetValue())
        if (eventID == ID_MARKOVSTART3):
            # start additional voice of markov process
            self.eventCaller.startTimedMarkov2(0, voice=2, paramType=self.markovTypeCtrl.GetValue())


    ## This method is called when any of the "markov stop" buttons are pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated from the button.
    #
    def onMarkovStop(self, event):

        # Retrieves the ID of the button that was pushed, 
        eventID = event.GetEventObject().GetId()

        if (eventID == ID_MARKOVSTOP1):
            # Stop all markov voices
            self.eventCaller.stopMarkov()
        if (eventID == ID_MARKOVSTOP2):
            # Stop second markov voice (voice 1)
            self.eventCaller.stopMarkov(1)
        if (eventID == ID_MARKOVSTOP3):
            # Stop third markov voice (voice 2)
            self.eventCaller.stopMarkov(2)


    ## This method is called when ENTER is pressed in the "markov voice range" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "markov voice range" textfield.
    #
    def onMarkovVoiceRange(self,event):
        # set range for markov melody
        rangeList = self.getFloatlistFromEvent(event)
        self.eventCaller.setRangeList(rangeList)


    ## This method is called when ENTER is pressed in the "out of range score" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "out of range score" textfield.
    #
    def onMarkovOutOfRangeScore(self,event):
        # set score for out of range pitches in markov melody (usually negative)
        self.eventCaller.setMarkovOutOfRangeScore(float(event.GetString()))


    ## This method is called when ENTER is pressed in the "event significance score" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "event significance score" textfield.
    #
    def onMarkovEventSignificanceScore(self,event):
        # set score for event significance in markov melody
        self.eventCaller.setMarkovEventSignificanceScore(float(event.GetString()))


    ## This method is called when ENTER is pressed in the "index following score" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "index following score" textfield.
    #
    def onMarkovIndexFollowScore(self,event):
        # set score for index following (original order) in markov melody
        self.eventCaller.setMarkovIndexFollowScore(float(event.GetString()))


    ## This method is called when ENTER is pressed in the "harmonic relations score" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "harmonic relations score" textfield.
    #
    def onMarkovHarmonicScore(self,event):
        # set (master weight) score for harmonic relationships between simultaneous voices
        self.eventCaller.setMarkovHarmonicScore(float(event.GetString()))


    ## This method is called when ENTER is pressed in the "harmonic interval set" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "harmonic interval set" textfield.
    #
    def onMarkovHarmonicSet(self,event):
        # set score for each harmonic interval, counted from the current new pitch to be generated in markov mel
        scorelist = self.getFloatlistFromEvent(event)
        self.eventCaller.setHarmonicIntervalScore(scorelist)


    ## This method is called when the "chorale start" buttons are pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "chorale1 start" button is pressed.
    #
    def onChoraleStart(self, event):

        # Retrieves the ID of the button that was pushed, 
        eventID = event.GetEventObject().GetId()
        # calculate ID of the button being pushed
        # NB! ID_Chorale1Start to ID_ChoraleXStart have to be sequential ID numbers
        voice = eventID - ID_Chorale1Start
        self.eventCaller.startChorale(voice, basePitch=60)
            

    ## This method is called when the "chorale stop" button is pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "chorale stop" button is pressed.
    #
    def onChoraleStop(self, event):

        # Retrieves the ID of the button that was pushed, 
        eventID = event.GetEventObject().GetId()
        # calculate ID of the button being pushed
        # NB! ID_Chorale1Stop to ID_ChoraleXStop have to be sequential ID numbers
        voice = eventID - ID_Chorale1Stop
        self.eventCaller.stopChorale(voice)


    ## Update the melodic interval series for the ruleChorale melody generator
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onRuleChoraleIntervalSeries(self, event):
        intervallist = self.getFloatlistFromEvent(event)
        self.eventCaller.setChoraleIntervalSeries(intervallist)


    ## Update the value in Interval Series GUI textbox
    #
    # @param self The object pointer.
    # @param value The interval series
    #
    def updateRuleChoraleIntervalSeriesTextbox(self, value):
        # update the value in GUI textbox
        self.ruleChoraleIntervalSeriesCtrl.Clear()
        self.ruleChoraleIntervalSeriesCtrl.WriteText('%s'%value)   


    ## Update the value in ruleChorale Voice Range GUI textbox
    #
    # @param self The object pointer.
    # @param value The voice range as a list
    #
    def updateRuleChoraleVoiceRangeTextbox(self, voiceRange):
        # update the value in GUI textbox
        rangeString = '%i, %i' %(tuple(voiceRange))            
        self.ruleChoraleVoiceRangeCtrl.Clear()
        self.ruleChoraleVoiceRangeCtrl.WriteText(rangeString)   


    ## Set the voice range for the rule chorale melody generator
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onRuleChoraleVoiceRange(self, event):
        '''
        Set the voice range for the rule chorale melody generator
        '''
        voicerangelist = self.getFloatlistFromEvent(event)
        self.eventCaller.setChoraleVoiceRange(voicerangelist)


    ##  Set the scores for each (of the 11) harmonic intervals.
    #
    #   Input is a list of scores, outputs a list of lists [[interval, score], [i,s]...]
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onRuleChoraleHarmonicIntervalSet(self, event):
        scorelist = self.getFloatlistFromEvent(event)
        self.eventCaller.setChoraleHarmonicIntervalSet(scorelist)

    ##  Set the harmonic score for the rule chorale melody generator,
    #   tilting the bias towards regarding harmony more importent than melody (intervals)
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onRuleChoraleHarmonicScoreWeight(self, event):
        self.eventCaller.setChoraleHarmonicScoreWeight(float(event.GetString()))
        
    ##  Set the scores for the normal, reversed, inverted and reverseinverted series mutations.
    #   The input is a list, outputs to 4 separate variables in ruleChorale
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onRuleChoraleMutationTypeScores(self, event):
        mutationScoreList = self.getFloatlistFromEvent(event)
        self.eventCaller.setChoraleMutationTypeScores(mutationScoreList)
        
    ##  Sets the score (normally negative) for changing mutation type in ruleChorale
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onRuleChoraleChangeMutationTypeScore(self, event):
        self.eventCaller.choraleChangeMutationType(float(event.GetString()))
        

    ##  Enable midi recording of interval series, clearing any previous interval series when recording new intervals
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onRecordEnableRuleChoraleIntervalSeries(self, event):
        self.eventCaller.setChoraleIntervalSeriesRecordEnable(event.IsChecked(), 0)


        
    #    def onAutoUpdateCcCompareValue(self, event):
    #        # auto update compare value for cross correlation
    #        self.eventCaller.autoUpdateCompValue = event.GetInt()

    ##  This method is called when the choraleVoiceInstr combobox is used
    #
    #  @param self The object pointer.
    #  @param event The event from the GUI
    #
    def onChoraleInstr(self, event):
        if event.GetString() == '---':
            return # the '---' instrument selection does have no action and is only used for displaying auto-generated instrumentation (voice not playing if '---' displayed
        eventID = event.GetEventObject().GetId()
        if eventID == ID_ChoraleInstrVoice1:
            voice = 0
        if eventID == ID_ChoraleInstrVoice2:
            voice = 1
        if eventID == ID_ChoraleInstrVoice3:
            voice = 2
        if eventID == ID_ChoraleInstrVoice4:
            voice = 3
        if eventID == ID_ChoraleInstrVoice5:
            voice = 4
        self.eventCaller.setChoraleVoiceInstrument(voice, event.GetString())


    ## Update the displayed instrument name in the chorale voice/instrument gui control
    #
    #  @param self The object pointer.
    #  @param voice The voice to updae the displayed instrument for
    #  @param instrument The instrument name to display
    #
    def updateChoraleInstrument(self, voice, instrument):
        # first format a string corresponding to the gui control method
        ctrl = 'self.choraleInstrVoice%iCtrl' %voice
        # eval the string to point to the actual gui control
        guiControl = eval(ctrl)
        # execute call to update gui control
        guiControl.SetValue(instrument)
    
    
    ## This method is called when the "markov order" spin-control is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "markov order" spin-control is changed.
    #
    def onMarkovOrder(self, event):
        value = event.GetInt()
        if value <= 3:
            self.eventCaller.setMarkovOrder(value)


    ## This method is called when ENTER is pressed in the "csound event" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "csound event" textfield.
    #
    def onCsoundEventEnter(self, event):
        # send event directly to csound
        csEvent = event.GetString()
        print (csEvent)
        self.eventCaller.setCsoundEvent(csEvent)


    ## This method is called when ENTER is pressed in the "tempo bpm" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "tempo bpm" textfield.
    #
    def onTempoBpmEnter(self, event):
        # tempo in bpm
        # use numbers only, convert to float
        self.eventCaller.theTime.bpm = float(event.GetString())

    ## Update the value in the "tempo bpm GUI textbox
    #
    # @param self The object pointer.
    # @param value The tempo value
    #
    def updateTempoBpmTextbox(self, value):
        # update the value in GUI textbox
        self.tempoBpmCtrl.Clear()
        valueString = str(value)[:4] # convert to string and get rig of excessive presicion
        self.tempoBpmCtrl.WriteText(valueString)


    ## This method is called when ENTER is pressed in the "import song" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "import song" textfield.
    #
    def onImportSongEnter(self, event):
        self.eventCaller.importSong(event.GetString())


    ## This method is called when ENTER is pressed in the "rewrite event significance" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "rewrite evetn significance" textfield.
    #
    def onRewriteEventSignificanceEnter(self, event):
        eventstring = event.GetString()
        for item in eventstring.split(','):
            try:
                value = float(item)
            except:
                songName = item
        self.eventCaller.rewriteEventSignificanceInSong(songName, value)
                          

    ## This method is called when the "noise start" button is pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "noise start" button is pressed.
    #
    def onNoiseStart(self, event):
        print 'noise on'
        self.eventCaller.autoPhiSemTrig = 1
        self.eventCaller.tidalNoise(1)


    ## This method is called when the "noise stop" button is pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "noise stop" button is pressed.
    #
    def onNoiseStop(self, event):
        print 'noise off'
        self.eventCaller.autoPhiSemTrig = 0
        self.eventCaller.tidalNoise(0)

    ## This method is called when the "Randsample" Start or Stop buttons are pressed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the button is pressed.
    #
    def onRandsample(self, event):
        eventID = event.GetEventObject().GetId()
        if eventID == ID_randsampleStart:
            self.eventCaller.setRandPlayerContinueFlag(1)
            self.eventCaller.startRandplayer()
        if eventID == ID_randsampleStop:
            self.eventCaller.setRandPlayerContinueFlag(0)

    ## This method is called when ENTER is pressed in the "Water Level", "WaterSpeed" or "WaterDirection" text controls
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the control
    #
    def onTWSparameterCtrl(self, event):
        eventID = event.GetEventObject().GetId()
        if eventID == ID_waterLevel:
            print 'waterLevel set to', float(event.GetString())
            paramName = 'waterLevel'
        if eventID == ID_waterSpeed:
            print 'waterSpeed set to', float(event.GetString())
            paramName = 'waterSpeed'
        if eventID == ID_waterDirection:
            print 'waterDirection set to', float(event.GetString())
            paramName = 'waterDirection'
        self.eventCaller.inputParameterMappings(paramName, float(event.GetString()))
        self.eventCaller.executeInputParameterMappings()

    ## This method is called when ENTER is pressed in the "Light Intensity" or "LightAverage" text controls
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the control
    #
    def onLightParameterCtrl(self, event):
        eventID = event.GetEventObject().GetId()
        if eventID == ID_lightIntensity:
            print 'light intensity set to', float(event.GetString())
            self.eventCaller.inputParameterMappings('lightIntensity', float(event.GetString()))            
        if eventID == ID_lightAverage:
            print 'light average set to', float(event.GetString())
            self.eventCaller.inputParameterMappings('lightAverage', float(event.GetString()))
        self.eventCaller.executeInputParameterMappings()

    ## This method is called when ENTER is pressed in the "temparature" or "temparatureAverage" text controls
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the control
    #
    def onTemperatureParameterCtrl(self, event):
        eventID = event.GetEventObject().GetId()
        if eventID == ID_temperature:
            print 'temperature set to', float(event.GetString())
            self.eventCaller.inputParameterMappings('temperature', float(event.GetString()))
        if eventID == ID_temperatureAverage:
            print 'temperature average set to', float(event.GetString())
            self.eventCaller.inputParameterMappings('temperatureAverage', float(event.GetString()))
        self.eventCaller.executeInputParameterMappings()

    ## This method is called when ENTER is pressed in the "moonPhase" text control
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the control
    #
    def onMoonPhaseCtrl(self, event):
        print 'moon phase set to', float(event.GetString())
        self.eventCaller.inputParameterMappings('moonPhase', float(event.GetString()))
        self.eventCaller.executeInputParameterMappings()


    ## This method is called from event caller, updating the input parameter values in the GUI
    #
    #  @param self The object pointer.
    #  @param name The name of the input parameter
    #  @ value The value to set it to
    #
    def updateInputParameters(self, name, value):
        valueString = str(value)[:6]    # convert to string and get rid of excessive precision
        ctrlString = 'self.' + name + 'Ctrl'
        control = eval(ctrlString)
        # update the value in GUI textbox
        control.Clear()
        control.WriteText(valueString)
        

    ## This method is called when the the "Filter Bw" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "Filter Bw" slider is changed.
    #
    # (redundant)
    #def onTwsFilterBw(self, event):
    #    self.eventCaller.sendControlToCsound("TwsFilterBw", event.GetInt()*0.001)

    ## This method is called when the the "Gliss Speed" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "Gliss Speed" slider is changed.
    #
    # (redundant)
    #def onTwsGlissSpeed(self, event):
    #    self.eventCaller.sendControlToCsound("TwsFilterGlissSpeed", event.GetInt()*0.001)
    
    ## This method is called when the the "Filter BaseFreq" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "FilterBaseFreq" slider is changed.
    #
    # (redundant)
    #def onTwsFilterBaseFreq(self, event):
    #    self.eventCaller.sendControlToCsound("TwsFilterBaseFreq", event.GetInt())

    ## This method is called when the the "Gliss Range" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "Gliss Range" slider is changed.
    #
    # (redundant)
    #def onTwsGlissRange(self, event):
    #    self.eventCaller.sendControlToCsound("TwsFilterGlissRange", event.GetInt())
    
    ## This method is called when the the "NoiseVariance" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "Noise Variance" slider is changed.
    #
    def onTwsNoiseVariance(self, event):
        self.eventCaller.sendControlToCsound("TwsNoiseVariance", event.GetInt()*0.01)

    ## This method is called when the the "NoiseFreq" slider is changed.
    #
    #  @param self The object pointer.
    #  @param event The event generated when the "Noise Freq" slider is changed.
    #
    def onTwsNoiseFreq(self, event):
        self.eventCaller.sendControlToCsound("TwsNoiseFreq", event.GetInt())

    # direct access to parameters, to be used until proper mapping is implemented

    ## This method is called when ENTER is pressed in the "beadSize" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "beadSize" textfield.    
    #
    def onTidalBeadSize(self, event):
        self.eventCaller.tws.beadSize = float(event.GetString())

    ## This method is called when ENTER is pressed in the "density" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "density" textfield.  
    #
    def onTidalDensity(self, event):
        self.eventCaller.tws.density = float(event.GetString())

    ## This method is called when ENTER is pressed in the "decay" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "decay" textfield.  
    #
    def onTidalDecay(self, event):
        self.eventCaller.tws.decay = float(event.GetString())

    ## This method is called when ENTER is pressed in the "brightness" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "brightness" textfield.  
    #
    def onTidalBrightness(self, event):
        self.eventCaller.tws.brightness = float(event.GetString())

    ## This method is called when ENTER is pressed in the "pitchSpread" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "pitchSpread" textfield.  
    #
    def onTidalPitchSpread(self, event):
        self.eventCaller.tws.pitchSpread = float(event.GetString())

    ## This method is called when ENTER is pressed in the "deltaNorm" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "deltaNorm" textfield.  
    #
    def onTidalDeltaNorm(self, event):
        self.eventCaller.tws.deltaNorm = float(event.GetString())

    ## This method is called when ENTER is pressed in the "deltaVariation" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed in the "deltaVariation" textfield.  
    #
    def onTidalDeltaVariation(self, event):
        self.eventCaller.tws.deltaVariation = float(event.GetString())


    ## This method is called when the playCloud button is pressed.
    # is starts playback of a particle cloud automation.
    #
    #  @param self The object pointer.
    #  @param event Not used
    #
    def onCloudPlay(self, event):
        self.eventCaller.playCloud()

    ## This method is called when an item of the cloudWave comboBox is selected
    # it selects the waveform (wave file) used in particle clouds
    #
    #  @param self The object pointer.
    #  @param event The name of the wave file
    #
    def onCloudWave(self, event):
        # Retrieves the ID of the comboBox that was pushed, 
        eventID = event.GetEventObject().GetId()
        waveNum = 0
        if eventID == ID_cloudWave1:
            waveNum = 1
        elif eventID == ID_cloudWave2:
            waveNum = 2
        elif eventID == ID_cloudWave3:
            waveNum = 3
        elif eventID == ID_cloudWave4:
            waveNum = 4
        self.eventCaller.cloudWaveSelect(waveNum, event.GetString())


    ## This method is called when the playCloudSequence button is pressed.
    # is starts playback of a sequence of particle cloud automation presets.
    #
    #  @param self The object pointer.
    #  @param event Not used
    #
    def onCloudSequencePlay(self, event):
        self.eventCaller.setCloudSequenceContinueFlag(1)
        self.eventCaller.cloudSequencePlay()
        self.eventCaller.cloudVolume('on')

    ## This method is called when the playCloudSequence button is pressed.
    # is starts playback of a sequence of particle cloud automation presets.
    #
    #  @param self The object pointer.
    #  @param event Not used
    #
    def onCloudSequenceStop(self, event):
        self.eventCaller.setCloudSequenceContinueFlag(0)
        self.eventCaller.cloudVolume('off')

    ## This method is called when the saveCloudSequence button is pressed.
    # is starts playback of a sequence of particle cloud automation presets.
    #
    #  @param self The object pointer.
    #  @param event Not used
    #
    def onCloudSequenceSave(self, event):
        self.eventCaller.cloudSequenceSave()

    ## This method is called when the recallCloudSequence button is pressed.
    # is starts playback of a sequence of particle cloud automation presets.
    #
    #  @param self The object pointer.
    #  @param event Not used
    #
    def onCloudSequenceRecall(self, event):
        self.eventCaller.cloudSequenceRecall()


    ## This method is called when ENTER is pressed in the "cloud amp" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed
    #    
    #def onCloudMasterAmp(self, event):
    #    print 'cloud master amp not implemented yet'
        
    ## This method is called when ENTER is pressed in the "cloud amp" textfield.
    #
    #  @param self The object pointer.
    #  @param event The event generated when ENTER is pressed
    #    
    def onCloudDuration(self, event):
        self.eventCaller.setCloudDuration(float(event.GetString()))

    ## This method is called when the cloud vertical scale slider is moved
    #
    #  @param self The object pointer.
    #  @param event The event generated when the slider is moved
    #    
    def onCloudTranspScale(self, event):
        self.eventCaller.sendControlToCsound('CloudTranspScale', float(event.GetInt()*0.01))

    ## This method is called when the cloud rate scale slider is moved
    #
    #  @param self The object pointer.
    #  @param event The event generated when the slider is moved
    #    
    def onCloudRateScale(self, event):
        self.eventCaller.sendControlToCsound('CloudRateScale', float(event.GetInt()*0.01))

    ## This method is called when the cloudTurbulence slider is moved
    #
    #  @param self The object pointer.
    #  @param event The event generated when the slider is moved
    #    
    def onCloudTurbulence(self, event):
        self.eventCaller.sendControlToCsound('CloudTurbulence', float(event.GetInt()*0.01))

    ## This method is called when the cloudTransparency slider is moved
    #
    #  @param self The object pointer.
    #  @param event The event generated when the slider is moved
    #    
    def onCloudTransparency(self, event):
        self.eventCaller.sendControlToCsound('CloudTransparency', float(event.GetInt()*0.01))

    ## This method is called when the cloudWidth slider is moved
    #
    #  @param self The object pointer.
    #  @param event The event generated when the slider is moved
    #    
    def onCloudWidth(self, event):
        self.eventCaller.sendControlToCsound('CloudWidth', float(event.GetInt()*0.01))

    ## This method is called when the cloudReverb slider is moved
    #
    #  @param self The object pointer.
    #  @param event The event generated when the slider is moved
    #    
    def onCloudReverb(self, event):
        self.eventCaller.sendControlToCsound('CloudReverbAmt', float(event.GetInt()*0.01))

    ## This method is called when the cloudDelay slider is moved
    #
    #  @param self The object pointer.
    #  @param event The event generated when the slider is moved
    #    
    def onCloudDelay(self, event):
        self.eventCaller.sendControlToCsound('CloudDelayAmt', float(event.GetInt()*0.01))

    ## This method is called when an item is selected in the cloud preset choiceList
    #
    #  @param self The object pointer.
    #  @param event The event generated when an item is selected
    #    
    def onCloudPresetMenu(self, event):
        print 'combo box selection', event.GetString()
        self.eventCaller.loadCloudPreset(event.GetString())
        
    ######## functions to set gui values

    ## Update the menu object in the Gui to reflect the presets in memory
    #
    #  @param self The object pointer
    #  @parame presetList The list of preset to be put in the menu (aka choice list)
    #
    def updateCloudPresetComboBox(self, presetList):
        # clear the combo box
        self.cloudPresetMenuCtrl.Clear()
        for item in presetList:
            # append the item to the combo box
            self.cloudPresetMenuCtrl.Append(item)

    ## Update the menu object in the Gui to reflect the particle wave files in memory
    #
    #  @param self The object pointer
    #  @param files The list of files to be put in the menu (aka choice list)
    #
    def updateCloudWaveComboBox(self, files):
        # clear the combo box
        self.cloudWave1Ctrl.Clear()
        self.cloudWave2Ctrl.Clear()
        self.cloudWave3Ctrl.Clear()
        self.cloudWave4Ctrl.Clear()
        for f in files:
            # append the item to the combo box
            self.cloudWave1Ctrl.Append(f)
            self.cloudWave2Ctrl.Append(f)
            self.cloudWave3Ctrl.Append(f)
            self.cloudWave4Ctrl.Append(f)

    ## Update the displayed wave in the cloud wave combo box
    #
    #  @param self The object pointer.
    #  @param waveNum The combo box to be updated, corresponds to particle wave channel
    #  @param waveName The name of the wave to select in the combo box
    #
    def updateCloudWave(self, waveNum, waveName):
        # first format a string corresponding to the gui control method
        ctrl = 'self.cloudWave%iCtrl' %waveNum
        # eval the string to point to the actual gui control
        guiControl = eval(ctrl)
        # execute call to update gui control
        guiControl.SetValue(waveName)

    ## Returns the first item in the list box, then deletes it from the list box
    #
    #  @param self The object pointer
    #  
    #def getAndDeleteFirstInCloudSequenceList(self):
    #        alist = self.cloudSequenceCtrl.GetStrings()
    #        try:
    #            first = alist.pop(0)
    #            self.cloudSequenceCtrl.SetStrings(alist)
    #            return first
    #        except:
    #            #print 'cloud sequence list empty'
    #            pass

    ## Updates the contents of the list box with the list of items in the argument
    #
    #  @param self The object pointer
    #  @param alist The list of items to write to the GUI control
    #  
    def setCloudSequenceList(self, cloudData):
        #print 'gui.cloudSequenceCtrl updated', cloudData
        self.cloudSequenceCtrl.SetStrings(cloudData)

    ## Update the value in cloud parameter GUI slider
    #
    # @param self The object pointer.
    # @param value The value to set the gui control to
    #
    def updateCloudParameter(self, name, value):
        # update the value in GUI control
        value = value * 100
        if name == 'transparency':
            self.cloudTransparencyCtrl.SetValue(value)   
        if name == 'turbulence':
            self.cloudTurbulenceCtrl.SetValue(value)   
        if name == 'reverb':
            self.cloudReverbCtrl.SetValue(value)   
        if name == 'delay':
            self.cloudDelayCtrl.SetValue(value)   
        if name == 'width':
            self.cloudWidthCtrl.SetValue(value)   

    ## Update the value in one of the input parameter textboxes
    #
    # @param self The object pointer.
    # @param name The name of the input parameter
    # @param value The value of the input parameter
    #
    def updateInputParameter(self, name, value):
        if name == 'lightIntensity':
            self.lightIntensityCtrl.SetValue(str(value))
        if name == 'temperature':
            self.temperatureCtrl.SetValue(str(value))
        


    ######## utility
        
    ## Parses an event from GUI textbox, and returns it as a list of floats.
    #
    #  @param self The object pointer.
    #  @param event The event to be parsed.
    #  @return List of floats representing the event.
    #
    def getFloatlistFromEvent(self, event):
        floatlist = []
        eventstring = event.GetString()
        for item in eventstring.split(','):
            try:
                value = float(item)
                floatlist.append(value)
            except:
                print 'illegal entry for list from GUI, use comma separated ints or floats (no parens or brackets)'
        return floatlist


    ######## system

    # Handle the window close event -- stop performance and
    # wait for Csound to exit, then destroy main window.
    def onCloseWindow(self, event):
        try:
            print "closing down everything"
            self.eventCaller.stopThreads()
            self.GetParent().Destroy()
        except:
            print 'error in closing down GUI'
