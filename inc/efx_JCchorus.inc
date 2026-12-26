
; ensemble chorus from Josep Comanjucosas String Ensemble
;LFOs
ivib	= 0.0001
ktimea	oscil	4, 0.2, giSine
ktimeb	oscil	4, 0.22, giSine, .333
ktimec	oscil	4, 0.24, giSine, .667

ktimed	oscil	1, 0.31, giSine
ktimee	oscil	1, 0.34, giSine, .333
ktimef	oscil	1, 0.37, giSine, .667

ktime1 = (ktimea + ktimed) * ivib
ktime2 = (ktimeb + ktimee) * ivib
ktime3 = (ktimec + ktimef) * ivib

;Chorus
adummy	delayr	.030
asig1	deltap3	ktime1 + .012
asig2	deltap3	ktime2 + .012
asig3 	deltap3	ktime3 + .012
	delayw	ain

aout	= (asig1 + asig2 + asig3) * 0.33
