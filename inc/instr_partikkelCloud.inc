;****************************************************************
; partikkel cloud master level
;****************************************************************
	instr 1200

	istart	= p4
	iend	= p5
	kvol	line istart, p3, iend
	chnset	kvol, "partikkelModuleVolume"

	endin
;****************************************************************


;****************************************************************
; partikkel cloud segment automation generator
;****************************************************************
	instr 1201

#include "inc/cloudSegmentControl.inc"

	endin
;****************************************************************

;****************************************************************
; partikkel cloud parameter override instr
;****************************************************************
	instr 1202
; not implemented yet
	endin

;****************************************************************
; partikkel generator
;****************************************************************
	instr 1203

$PartikkelInstrCloud(1)
$PartikkelInstrCloud(2)
$PartikkelInstrCloud(3)
$PartikkelInstrCloud(4)

#include "inc/partikkel_routing.inc"

;**********
iVoiceGroup	= p4			; voice group for partikkel cloud
#include "inc/VoiceGroup_aoutChn.inc"

	endin
;****************************************************************

;****************************************************************
; delay effect, integrated as part of partikkel cloud generator
;****************************************************************
	instr 1210

ain	chnget	"CloudDelaySend"
	chnclear "CloudDelaySend"

#include "inc/efx_cloudDelay.inc"

;**********
iVoiceGroup	= p4			; voice group for partikkel cloud
#include "inc/VoiceGroup_aoutChn.inc"

	endin
;****************************************************************

;****************************************************************
; reverb effect, integrated as part of partikkel cloud generator
;****************************************************************
	instr 1211

ain	chnget	"CloudReverbSend"
	chnclear "CloudReverbSend"

kfblvl	init 0.87 	; to be set via chn "cloudReverbSize"

#include "inc/efx_reverbsc.inc"

;**********
iVoiceGroup	= p4			; voice group for partikkel cloud
#include "inc/VoiceGroup_aoutChn.inc"

	endin
;****************************************************************

