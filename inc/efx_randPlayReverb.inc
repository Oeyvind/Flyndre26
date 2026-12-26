
; reverb effect
; ain1, ain2 is input, aLeft and aRight are outputs

adenorm		rand	giDenorm
ain1		= ain1 + adenorm
ain2		= ain2 + adenorm


kfblvl	= 0.92 	
kfco	= 5000
israte	= sr
ipitchm	= 0.99
aLeft, aRight reverbsc ain1, ain2, kfblvl, kfco, israte, ipitchm

