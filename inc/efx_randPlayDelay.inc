
; delay effect
; ain is input, aLeft and aRight are outputs

; line1 delay time X4
; line2 delay time X3
; feedback via LFO modulated bandpass filters

; controls: time, feed
kFeedback	= 0.3
aDelTime	= 250 ; delay time in milliseconds for vdelay
imaxdel1	= 5000
imaxdel2	= 3000

; input, the signal ain is considered an excisting input signal to this module
adenorm		rand	giDenorm
ain		= ain + adenorm
ain1		init	0
ain2		init	0

; delay processing
aDly1		vdelay	ain1, aDelTime*4, imaxdel1
aDly2		vdelay	ain2, aDelTime*3, imaxdel2

; filtering
kLFO1		oscil	1, 0.3, giSine
kLFO2		oscil	1, 0.35, giSine
kBpFreq1	= 1000 + (kLFO1*500)
kBpFreq2	= 1500 + (kLFO2*750)
kBpBw1		= kBpFreq1 * 0.4
kBpBw2		= kBpFreq2 * 0.4
aDly1		butterbp aDly1, kBpFreq1, kBpBw1
aDly2		butterbp aDly2, kBpFreq2, kBpBw1

; feedback
ain1		= ain + (aDly1 * kFeedback * 0.75)
ain2		= ain + (aDly2 * kFeedback)

aLeft	= aDly1
aRight 	= aDly2

