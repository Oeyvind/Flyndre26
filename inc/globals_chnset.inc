
; initialize global chn channels
	chn_a	"AuxReverbSend", 3
	chn_a	"MasterOutLeft", 3
	chn_a	"MasterOutRight", 3
	chn_k	"MasterLevel", 3

; particle related channels
	chn_k	"partikkelModuleVolume", 3 ; master volume for partikkel
	chnset	1, "partikkelModuleVolume"

	chn_a	"audioFeedback1", 3	; audio feedback for partikkel FM

	chn_k	"particleWave1", 3	; waveform for particle cloud
	chn_k	"particleWave2", 3	; --"--
	chn_k	"particleWave3", 3
	chn_k	"particleWave4", 3
	chnset	0, "particleWave1"
	chnset	1, "particleWave2"
	chnset	2, "particleWave3"
	chnset	3, "particleWave4"

	chn_k	"CloudTranspScale", 3	; transposition scale of cloud
	chnset	1, "CloudTranspScale"
	chn_k	"CloudRateScale", 3	; rate scale of cloud
	chnset	1, "CloudRateScale"
	chn_k	"CloudTurbulence", 3	; turbulence in cloud
	chnset	0, "CloudTurbulence"
	chn_k	"CloudTransparency", 3 	; transparency of cloud
	chnset	0, "CloudTransparency"

; Tidal water sound related channels
	chnset 0.015, "TwsFilterGlissSpeed" 
	chnset 0.05, "TwsFilterBw"
	chnset 440, "TwsFilterBaseFreq"
	chnset 10, "TwsFilterGlissRange"
	chnset 10000, "TwsNoiseFreq"

; randPlayer related channels
	chn_a	"rPlayDelaySend", 3
	chn_a	"rPlayReverbSendL", 3
	chn_a	"rPlayReverbSendR", 3
	chn_k	"rPlayHipassFreq", 3


; initialize master level
	chnset	0.5, "MasterLevel"

; initialize cloud grain rate chn values (to avoid divide by zero errors)
	chnset	1, "v1GrRate"
	chnset	1, "v2GrRate"
	chnset	1, "v3GrRate"
	chnset	1, "v4GrRate"

; initialize master level
	chnset	0.5, "StringSynthCutoff"


; hack , as Python (csound.InputMessage) do not allow string arguments
#include "inc/chnStrset.inc"


