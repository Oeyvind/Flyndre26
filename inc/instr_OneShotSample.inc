
iVoiceGroup	= p4
ivelocity	= p6/127 ; simple mapping of midi type velocity data)
ipan		= p7
Sfname		strget	p5
ifno		chnget	Sfname
;print ftlen(ifno)
p3		= ftlen(ifno) /sr	; one shot sample playback
a1		loscil	iampScale*ivelocity, 1, ifno, 1

#include "inc/efx_hipassWithAmpCompensate.inc"

aLeft	= a1 * ipan
aRight	= a1 * (1-ipan)
#include "inc/VoiceGroup_aoutChn.inc"

