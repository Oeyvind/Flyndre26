	sr	=	44100
	ksmps	=	200

	nchnls	=	2

	giDenorm	init 0.00000000000000001
	giMasterVolScale init 0.6

	massign	1, -1
	massign	2, -1
	massign	3, -1
	massign	4, -1
	massign	5, -1
	massign	6, -1
	massign	7, -1
	massign	8, -1
	massign	9, -1
	massign	10, -1
	massign	11, -1
	massign	12, -1
	massign	13, -1
	massign	14, -1
	massign	15, -1
	massign	16, -1

#include "inc/globals_chnset.inc"
#include "inc/globals_ftables.inc"
;#include "inc/opcode_sparkle.inc"	; creates problems with parsing of other globals, csound code pasted into instrument that uses the opcode
#include "inc/macro_partikkel_instr_cloud.inc"
#include "inc/globals_macros.inc"


;****************************************************************
	instr 1
;#include "inc/globals_vstLoad.inc"
;puts	"VST instruments loaded", 1
	endin

;****************************************************************
	instr 2
;#include "inc/globals_vstBankLoad.inc"
;puts	"VST banks loaded", 1
	endin

;****************************************************************
	instr 5
turnoff		; i-time only
#include "inc/loadPartikkelSamples.inc"
	endin
;****************************************************************
	instr 6
turnoff		; i-time only
#include "inc/loadDeferredSamples.inc"
	endin

;****************************************************************
;	instr 21
;#include "inc/midihandling.inc"
;	endin

;****************************************************************
	instr 31
; control instrument, interpolate channel values from "current value" to "target value"
#include "inc/interpolateChnValues.inc"
	endin
;****************************************************************

;****************************************************************
instr 41
;test
print p1,p2,p3
a1	oscil	2000, 440, giSine
	outs	a1, a1
endin
;****************************************************************

; instr 501
#include "inc/VoiceGroup_handler.inc"


;****************************************************************
;instr 1001, 1999
#include "inc/melody_instr.inc"
#include "inc/instr_tidalNoise.inc"
#include "inc/instr_partikkelCloud.inc"

#include "inc/randPlayerInstruments.inc"

;****************************************************************
;****************************************************************
;instr 8000 to 8999
#include "inc/VoiceGroupMixerChannel.inc"

;****************************************************************
;instr 9000 to 9999
#include "inc/global_aux_efx.inc"   ; instr 9899
#include "inc/audioWriteToDisk.inc" ; instr 9998
#include "inc/global_audio_out.inc" ; instr 9999
;****************************************************************
