

a1		chnget	"partikkelOut1"
a2		chnget	"partikkelOut2"
a3		chnget	"partikkelOut3"
a4		chnget	"partikkelOut4"

kPartikkelVol	chnget	"partikkelModuleVolume"
a1		= a1 * kPartikkelVol
a2		= a2 * kPartikkelVol
a3		= a3 * kPartikkelVol
a4		= a4 * kPartikkelVol


; delay send
kdelayAmt 	chnget	"CloudDelayAmt"
aDelay		= a3 * kdelayAmt
a3		= a3 * (1-kdelayAmt)
		chnmix	aDelay, "CloudDelaySend"

; reverb send
kreverbAmt 	chnget	"CloudReverbAmt"
aReverb		= a4 * kreverbAmt
a4		= a4 * (1-kreverbAmt)
		chnmix	aReverb, "CloudReverbSend"


; stereo displacement (width) of grain ch1 and 2, ch3 and 4, in pairs
kWidth		chnget	"CloudWidth"				; stereo width 
aw1		= a1 
aw2		= a2
aw3		= a3
aw4		= a4
a1		= (aw1 + (aw2 * (1-kWidth))) * ((kWidth*0.35)+0.65)
a2		= (aw2 + (aw1 * (1-kWidth))) * ((kWidth*0.35)+0.65)
a3		= (aw3 + (aw4 * (1-(kWidth*0.5)))) * ((kWidth*0.35)+0.65)
a4		= (aw4 + (aw3 * (1-(kWidth*0.5)))) * ((kWidth*0.35)+0.65)

aLeft		= a1 + a3
aRight		= a2 + a4

; clear partikkel channels
		chnclear "partikkelOut1"
		chnclear "partikkelOut2"
		chnclear "partikkelOut3"
		chnclear "partikkelOut4"

