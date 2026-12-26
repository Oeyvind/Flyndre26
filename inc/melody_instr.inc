
;****************************************************************
; melody instr
;****************************************************************
	instr 1001
	
	iampScale	= 0.6	; general amp of this instr

#include "inc/instr_standardparameters.inc"

	iattack		= (iDur < 0.1 ? 0.1*iDur : 0.01)
	irelease	= (iDur < 0.1 ? iDur-iattack : 0.1)  
	amp		linenr	1, iattack, irelease, 0.01
	
#include "inc/instr_readVoiceGroupChannels_standard.inc"

	a1		oscil	iamp, kcps, 93
	a1		= a1 * amp

	aLeft		= a1 * ipan
	aRight		= a1 * (1-ipan)

;**********
#include "inc/VoiceGroup_aoutChn.inc"

	endin

;****************************************************************

;****************************************************************
; SinFM melody instr with expression
;****************************************************************
	instr 1002
	
	iampScale	= 0.35	; general amp of this instr

#include "inc/instr_standardparameters.inc"

	iattack		= (iDur < 0.1 ? 0.1*iDur : 0.01)
	irelease	= (iDur < 0.1 ? iDur-iattack : 0.1)  
	amp		linenr	1, iattack, irelease, 0.01
	
#include "inc/instr_readVoiceGroupChannels_standard.inc"

; expression part, FM, takes Expression1 as input, maps out sonic variation
	iFMatck		= 1-iExpression1
	iFMrel		= 0.2
	iFMstart	= 1
	iFMend		= 1
	iFMvarAmp	limit iExpression1-0.4, 0, 1
	iFMvarFq	limit 7/p3, 1, 4
	kFMamt		= (0.5 + iExpression1) * kcps * 4
	kfmEnv1		linseg	0, iFMatck, 1, iDur-iFMatck-iFMrel, 1, iFMrel, 0
	kfmEnv2		line	iFMstart, iDur, iFMend
	
	kfmVar		oscil	iFMvarAmp, iFMvarFq, 93	; lfo
	kfmVarFact	line	0, p3, 1
	kfmVar		= (kfmVar + iFMvarAmp)* kfmVarFact

	kfmEnv		= ((kfmEnv1 * kfmEnv2) + kfmVar) * kFMamt
	afm		oscil	kfmEnv, kcps*3, 93

	a1		oscil	iamp, kcps+afm, 93
	a1		= a1 * amp * iampScale

	aLeft		= a1 * ipan
	aRight		= a1 * (1-ipan)

;**********
#include "inc/VoiceGroup_aoutChn.inc"

	endin

;****************************************************************

;****************************************************************
; fof melody instr
;****************************************************************
	instr 1003

	iampScale	= 0.2	; general amp of this instr

#include "inc/instr_standardparameters.inc"

; main envelope
iStdLength	= 4.0
iEnvScale	= (p3 > iStdLength || p3 < 0 ? 1 : p3/iStdLength) 
iatkT		= 0.2 * iEnvScale
idecT		= 1 * iEnvScale
isusL		= 0.6
irelT		= 1.3 * iEnvScale
isusT		= p3 - iatkT - idecT ;- irelT
p3 		= p3 + irelT
iSum		= iatkT + idecT + isusT + irelT
amp		linseg	0, iatkT, 1, idecT, isusL, isusT, isusL, irelT, 0
amp		= amp * iamp

#include "inc/instr_readVoiceGroupChannels_standard.inc"

#include "inc/instr_Fof1.inc"

	aLeft		= a1 * ipan
	aRight		= a2 * (1-ipan)

;**********
#include "inc/VoiceGroup_aoutChn.inc"

	endin


;****************************************************************

;****************************************************************
; fof Zyne instr
;****************************************************************
	instr 1004
	
	iampScale	= 3.0	; general amp of this instr
	
#include "inc/instr_standardparameters.inc"

; main envelope
iStdLength	= 4.0
iEnvScale	= (p3 > iStdLength || p3 < 0 ? 1 : p3/iStdLength) 
iatkT		= 1.2 * iEnvScale
idecT		= 1 * iEnvScale
isusL		= 0.6
irelT		= 1.3 * iEnvScale
isusT		= p3 - iatkT - idecT ;- irelT
p3 		= p3 + irelT
iSum		= iatkT + idecT + isusT + irelT
amp		linseg	0, iatkT, 1, idecT, isusL, isusT, isusL, irelT, 0
amp		= amp * iamp

; (amp envelope not inside fofZyne instr)
#include "inc/instr_FofZyne.inc"
a2 = a1
#include "inc/instr_FofZyne.inc"

	aLeft		= a1 * ipan * amp
	aRight		= a2 * (1-ipan) * amp

;**********
#include "inc/VoiceGroup_aoutChn.inc"


	endin

;****************************************************************

;****************************************************************
; Vibraphone instr
;****************************************************************
	instr 1005

	iampScale	= 0.3

#include "inc/instr_standardparameters.inc"
#include "inc/mellotron_standard.inc"

#include "inc/vibsample_instr.inc"

	aLeft		= a1 * ipan
	aRight		= a1 * (1-ipan)
;**********
#include "inc/VoiceGroup_aoutChn.inc"

	endin

;****************************************************************


;****************************************************************
; marimba sample
;****************************************************************
	instr 1006
	iampScale	= 0.4

#include "inc/instr_standardparameters.inc"
#include "inc/mellotron_standard.inc"

#include "inc/marimbatone_instr.inc"

	aLeft		= a1 * ipan
	aRight		= a2 * (1-ipan)
;**********
#include "inc/VoiceGroup_aoutChn.inc"

	endin

;****************************************************************

;****************************************************************
; fofVoice control instr
;****************************************************************
	instr 1007

	iampScale	= 1	; leave at 1

#include "inc/instr_standardparameters.inc"
p3	= p3 * 1.1
kamp	adsr	0.01, 0.2, 1.0, 0.1
iVelAmp table iVel, giFofVoiceVelocityCurve
kamp	= kamp * iVelAmp

	chnset kamp, "fofVoiceAmpTrigger1"
	icps	= icps * 0.5
	chnset icps, "FofVoiceCps1"

	endin
;*********************************************************************
;****************************************************************
; fofVoiceSoft control instr
;****************************************************************
	instr 1008

	iampScale	= 1	; leave at 1
#include "inc/instr_standardparameters.inc"
p3	= p3 * 1.1
kamp	adsr	0.01, 0.2, 1.0, 0.1
iVelAmp table iVel, giFofVoiceVelocityCurve
kamp	= kamp * iVelAmp
	chnset kamp, "fofVoiceSoftAmpTrigger2"
	chnset icps, "FofVoiceSoftCps2"
	endin
;*********************************************************************
;****************************************************************
; fofVoiceSoft control instr
;****************************************************************
	instr 1009

	iampScale	= 1	; leave at 1
#include "inc/instr_standardparameters.inc"
p3	= p3 * 1.1
kamp	adsr	0.01, 0.2, 1.0, 0.1
iVelAmp table iVel, giFofVoiceVelocityCurve
kamp	= kamp * iVelAmp
	chnset kamp, "fofVoiceSoftAmpTrigger3"
	chnset icps, "FofVoiceSoftCps3"
	endin
;*********************************************************************
;****************************************************************
; fofVoice control instr
;****************************************************************
	instr 1010

	iampScale	= 1	; leave at 1

#include "inc/instr_standardparameters.inc"
p3	= p3 * 1.1
kamp	adsr	0.01, 0.2, 1.0, 0.1
iVelAmp table iVel, giFofVoiceVelocityCurve
kamp	= kamp * iVelAmp

	chnset kamp, "fofVoiceAmpTrigger4"
	icps	= icps * 0.5
	chnset icps, "FofVoiceCps4"

	endin
;*********************************************************************
;****************************************************************
; fofVoice control instr
;****************************************************************
	instr 1011

	iampScale	= 1	; leave at 1

#include "inc/instr_standardparameters.inc"
p3	= p3 * 1.1
kamp	adsr	0.01, 0.2, 1.0, 0.1
iVelAmp table iVel, giFofVoiceVelocityCurve
kamp	= kamp * iVelAmp

	chnset kamp, "fofVoiceAmpTrigger5"
	icps	= icps * 0.5
	chnset icps, "FofVoiceCps5"

	endin
;*********************************************************************

;****************************************************************
; vst instrument, String Synth 
;****************************************************************
	instr 1012

iampScale 	= 0.5
p3 		= p3 + 0.2

#include "inc/instr_standardparameters.inc"
print iamp
inum		= iNote + 12
#include "inc/instr_StringSynth.inc"

aLeft		= a1
aRight		= aLeft
;**********
#include "inc/VoiceGroup_aoutChn.inc"

	endin
;*********************************************************************

;****************************************************************
; vst instrument, Solina Violin
;****************************************************************
	instr 1013

iampScale 	= 0.5
p3 		= p3 + 0.2

#include "inc/instr_standardparameters.inc"
inum		= iNote
#include "inc/instr_SolinaViolin.inc"

aLeft		= a1
aRight		= aLeft
;**********
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;*********************************************************************
;****************************************************************
; vst instrument, Solina Viola
;****************************************************************
	instr 1014

iampScale 	= 1

#include "inc/instr_standardparameters.inc"
inum		= iNote
#include "inc/instr_SolinaViola.inc"

aLeft		= a1
aRight		= aLeft
;**********
#include "inc/VoiceGroup_aoutChn.inc"

	endin
;*********************************************************************


;****************************************************************
; Mellotron instrument
;****************************************************************
	instr 1016
iampScale = 0.7
#include "inc/instr_standardparameters.inc"
#include "inc/mellotron_standard.inc"
$instr_MTsampl(Flutes)
; remove some low end
a1		atone	a1, 500
ain 		= a1
#include "inc/efx_JCchorus.inc"
aLeft		= aout
aRight		= aLeft
;**********
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;****************************************************************

	instr 1017
; available
print p3
	endin
;****************************************************************
	instr 1018
iampScale = 0.7
#include "inc/instr_standardparameters.inc"
#include "inc/mellotron_standard.inc"
$instr_MTsampl(Choir3)
ain 		= a1
#include "inc/efx_JCchorus.inc"
aLeft	= aout * ipan
aRight	= aout * (1-ipan)
;**********
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;****************************************************************
	instr 1019
iampScale = 0.62
#include "inc/instr_standardparameters.inc"
#include "inc/mellotron_standard.inc"
$instr_MTsampl(BoysChoir)
ain 		= a1
#include "inc/efx_JCchorus.inc"
aLeft	= aout * ipan
aRight	= aout * (1-ipan)
;**********
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;****************************************************************
	instr 1020
iampScale = 0.4
#include "inc/instr_standardparameters.inc"
#include "inc/mellotron_standard.inc"
$instr_MTsampl(B_Strings)
aLeft	= a1 * ipan
aRight	= a1 * (1-ipan)
;**********
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;****************************************************************





;****************************************************************
;**** ALWAYS ON INSTR *** and their note off security control instrs
;****************************************************************

;****************************************************************
; fofVoice all notes off instr
;****************************************************************
	instr 1029

; reset the amp trigger channels by first trigging them (value > 0.3)
; then releaseTrig them (value < 0.3)
kresetVal	init 0.4
	chnset 0, "fofVoiceAmpTrigger1"
	chnset 0, "fofVoiceAmpTrigger2"
	chnset 0, "fofVoiceAmpTrigger3"
	chnset 0, "fofVoiceAmpTrigger4"
	chnset 0, "fofVoiceAmpTrigger5"
kresetVal 	= 0

ktime	timeinsts
if ktime < 0.5 goto end

; reset frequency of fof voice generators, as they use more CPU power when plyaing high freqs
freqReset:
	chnset 0, "FofVoiceCps1"
	chnset 0, "FofVoiceCps2"
	chnset 0, "FofVoiceCps3"
	chnset 0, "FofVoiceCps4"
	chnset 0, "FofVoiceCps5"

end:
	endin


;****************************************************************
; fofVoice formant control, and fof voice instr "keep alive" hack
;****************************************************************
	instr 1030

;kform 	oscil	2, 0.2, giTri
;kform	= int(kform + 2.5)

	kform chnget "FofVoiceFormant1"
; copy formant for voice 1 to other voices
	chnset kform, "FofVoiceFormant2"
	chnset kform, "FofVoiceFormant3"
	chnset kform, "FofVoiceFormant4"
	chnset kform, "FofVoiceFormant5"

	endin

;****************************************************************
; fofVoice synthesis instr
;****************************************************************
	instr 1031

iVoiceGroup = p4
iAmpScale	= (1/dbamp(84)) * 0.0024

kampTrigger	chnget "fofVoiceAmpTrigger1"
kfreq		chnget "FofVoiceCps1"
kform 		chnget "FofVoiceFormant1"

;mono instr envelope control
#include "inc/fofVoice_envelope.inc"
;output of fofVoice_instr is named aout
#include "inc/fofVoice_instr.inc"

ain	= aout

#include "inc/efx_JCchorus.inc"
;**********
ipan	= 0.16
aLeft	= aout * ipan
aRight	= aout * (1-ipan)
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;*********************************************************************
;****************************************************************
; fofVoice Soft synthesis instr
;****************************************************************
	instr 1032

iVoiceGroup = p4
iAmpScale	= (1/dbamp(84)) * 0.0028
kampTrigger	chnget "fofVoiceSoftAmpTrigger2"
kfreq		chnget "FofVoiceSoftCps2"
kform 		chnget "FofVoiceFormant2"

;mono instr envelope control
#include "inc/fofVoice_envelope.inc"
;output of fofVoice_instr is named aout
#include "inc/fofVoiceSoft_instr.inc"

ain	= aout

#include "inc/efx_JCchorus.inc"
;**********
ipan	= 0.66
aLeft	= aout * ipan
aRight	= aout * (1-ipan)
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;*********************************************************************
;****************************************************************
; fofVoice Soft synthesis instr
;****************************************************************
	instr 1033

iVoiceGroup = p4
iAmpScale	= (1/dbamp(84)) * 0.0028
kampTrigger	chnget "fofVoiceSoftAmpTrigger3"
kfreq		chnget "FofVoiceSoftCps3"
kform 		chnget "FofVoiceFormant3"

;mono instr envelope control
#include "inc/fofVoice_envelope.inc"
;output of fofVoice_instr is named aout
#include "inc/fofVoiceSoft_instr.inc"

ain	= aout

#include "inc/efx_JCchorus.inc"
;**********
ipan	= 0.5
aLeft	= aout * ipan
aRight	= aout * (1-ipan)
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;*********************************************************************
;****************************************************************
; fofVoice synthesis instr
;****************************************************************
	instr 1034

iVoiceGroup = p4
iAmpScale	= (1/dbamp(84)) * 0.0028
kampTrigger	chnget "fofVoiceAmpTrigger4"
kfreq		chnget "FofVoiceCps4"
kform 		chnget "FofVoiceFormant4"

;mono instr envelope control
#include "inc/fofVoice_envelope.inc"
;output of fofVoice_instr is named aout
#include "inc/fofVoice_instr.inc"

ain	= aout

#include "inc/efx_JCchorus.inc"
;**********
ipan	= 0.33
aLeft	= aout * ipan
aRight	= aout * (1-ipan)
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;*********************************************************************
;****************************************************************
; fofVoice synthesis instr
;****************************************************************
	instr 1035

iVoiceGroup = p4
iAmpScale	= (1/dbamp(84)) * 0.0028
kampTrigger	chnget "fofVoiceAmpTrigger5"
kfreq		chnget "FofVoiceCps5"
kform 		chnget "FofVoiceFormant5"

;mono instr envelope control
#include "inc/fofVoice_envelope.inc"
;output of fofVoice_instr is named aout
#include "inc/fofVoice_instr.inc"

ain	= aout

#include "inc/efx_JCchorus.inc"
;**********
ipan	= 0.84
aLeft	= aout * ipan
aRight	= aout * (1-ipan)
#include "inc/VoiceGroup_aoutChn.inc"
	endin
;*********************************************************************
;*********************************************************************


;*********************************************************************

;****************************************************************
; all notes off vst instrument, String Synth 
;****************************************************************
	instr 1048

	endin
;*********************************************************************

;****************************************************************
; all notes off vst instrument, Solina Violin
;****************************************************************
	instr 1049

	endin
;*********************************************************************

;****************************************************************
; vst global audio instr StringSynth
;****************************************************************
	instr 1050
	endin
;*********************************************************************
;****************************************************************
; vst global audio instr, SolinaViolin
;****************************************************************
	instr 1051

	endin
;*********************************************************************
;****************************************************************
; vst global audio instr, SolinaViola
;****************************************************************
;	instr 1052

;iVoiceGroup = p4
;iScale		= 1/32768
;a0		= 0 ; bogus
;aLeft,aRight 	vstaudiog giVSTSolinaViola, a0, a0 
;aLeft		= aLeft * iScale
;aRight		= aRight * iScale
;**********
;#include "inc/VoiceGroup_aoutChn.inc"
;	endin
;*********************************************************************
