
; ftables
giSawDown	ftgen 	0, 0, 8192, 7, 1, 8192, 0		; saw down, positive only
giBellCurve	ftgen	0, 0, 8192, -19, 1, 0.5, 270, 0.5 	; bell shaped sinoid, positive only
giLinearRise	ftgen	0, 0, 8193,  7, 0, 8182, 1		;Straight line rise
giSigmoRise	ftgen	0, 0, 8193, 19, 0.5, 1, 270, 1		; rising sigmoid 
giSquare	ftgen	0, 0, 4097, 7, 1, 2048, 1, 0, -1, 2048, -1,
giSaw		ftgen	0, 0, 8193, 7, 1, 8291, -1
giSine		ftgen	0, 0, 65537, 10, 1
giTri		ftgen	0, 0, 8193, 7, 0, 2048, 1, 4096, -1, 2048, 0
giCosine	ftgen	0, 0, 8193, 9, 1, 1, 90

giStandardVelocityCurve	ftgen	0, 0, 128, -27,\		; velocity to amp for standard use
				0, 	0,	\		; format: velocity, amp
				40, 	0.7,	\
				60, 	0.9,	\
				90,	0.99,	\
				128,	1.0

giVelocityCurveCompress	ftgen	0, 0, 128, -27,\		; velocity curve for Solina Violin
				0, 	0,	\		; format: velocity, amp
				40, 	60,	\
				70, 	90,	\
				90,	100,	\
				128,	115

giFofVoiceVelocityCurve	ftgen	0, 0, 128, -27,\		; velocity to amp for fofVoice
				0, 	0,	\		; format: velocity, amp
				1, 	0.3,	\
				40, 	0.7,	\
				60, 	0.9,	\
				90,	0.99,	\
				128,	1.0

giHipassAmpCompensate	ftgen 	0, 0, 16384, -27,\		; amp adjust relative to frequency 
				0, 	1,	\		; format: freq, amp
				100, 	1.1,	\
				500, 	1.25,	\
				1000, 	1.7,	\
				2000, 	4,	\
				4000, 	9,	\
				16384, 	20	

giBeadFreqAmpAdjust	ftgen	0, 0, 16384, -27,\		; amp adjust relative to frequency 
				0, 	0.045,	\		; format: freq, amp
				300, 	0.045,	\		; 
				600, 	0.021,	\
				850,	0.023,	\
				1000, 	0.033, 	\
				1200,	0.06,	\
				1500,	0.10,	\
				1900,	0.15, 	\
				5500,	1.0,	\
				16384,	1.0	

giSquareBand100	ftgen	0, 0, 65536, 30, giSquare, 1, 120,		; cps = 100
giSquareBand300	ftgen	0, 0, 65536, 30, giSquare, 1, 50		; cps = 300
giSquareBand750	ftgen	0, 0, 65536, 30, giSquare, 1, 25		; cps = 750
giSquareBand1300 ftgen	0, 0, 65536, 30, giSquare, 1, 12		; cps = 1300
giSquareBand2400 ftgen	0, 0, 65536, 30, giSquare, 1, 5			; cps = 2400

giZyneOct	ftgen	0, 0, 262144, 1, "samples/Zyne_Oct.wav", 0, 0, 0

; partikkel
#include "inc/ftables_envelopes.inc"
#include "inc/ftables_masks.inc"


; fofVoice
#include "inc/fofVoice_ftables.inc"

; vib
#include "inc/vibsample_ftables.inc"

; marimba
#include "inc/marimba_ftables.inc"


; mellotron ***************************
#include "inc/macro_instr_MTsampl.inc"

#include "inc/macro_MT_ftgen.inc"

$MTload(Flutes)
$MTload(Ch_Voices)
$MTload(Choir3)
$MTload(BoysChoir)
$MTload(B_Strings)

#include "inc/macro_instr_Samploop.inc"

#include "inc/macro_SampleLoad.inc"
$SampleLoad(SolinaViola)
$SampleLoad(SolinaViolin)
$SampleLoad(StringSynth)

; ***************************

