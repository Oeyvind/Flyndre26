
; randPlayer instruments
	instr 1301
	iampScale = 0.45

; hipass filter for randPlayer
kfreq	chnget "rPlayHipassFreq"
kfreq	= kfreq * 0.4
#include "inc/instr_OneShotSample.inc"

; hipass filter for randPlayer, for efx sends (direct signal filtering inside oneshotsample include)
kfreq	chnget "rPlayHipassFreq"
#include "inc/efx_hipassWithAmpCompensate.inc"

	chnset a1, "rPlayDelaySend"
	chnset aLeft, "rPlayReverbSendL"
	chnset aRight, "rPlayReverbSendR"
	endin

	instr 1303
ain	chnget "rPlayDelaySend"
kDlyLev chnget "rPlayDelayLevel"
ain	= ain * kDlyLev
#include "inc/efx_randPlayDelay.inc"
iVoiceGroup = p4
#include "inc/VoiceGroup_aoutChn.inc"
	chnmix aLeft, "rPlayReverbSendL"
	chnmix aLeft, "rPlayReverbSendR"
	endin

	instr 1304
ain1	chnget "rPlayReverbSendL"
ain2	chnget "rPlayReverbSendR"
iRevbLev = 0.4
ain1	= ain1 * iRevbLev
ain2	= ain2 * iRevbLev
#include "inc/efx_randPlayReverb.inc"
iVoiceGroup = p4
#include "inc/VoiceGroup_aoutChn.inc"
	chnclear "rPlayReverbSendL"
	chnclear "rPlayReverbSendR"

	endin

