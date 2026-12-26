
; sending midi out from activated csound instr
krelease release

; midi out
ktrig	init 1
kchn	= 1
knum	= iNote
kvel	= iVel
midion2	kchn, knum, kvel, ktrig
ktrig	= 0

ktrig1	trigger	krelease, 0.5, 0
kvelOff	= 0
midion2	kchn, knum, kvelOff, ktrig1
