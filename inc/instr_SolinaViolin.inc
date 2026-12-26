
; get cps from midi note number
ioct	= int((inum/12)+2)
ipc	= (inum%12)*0.01
ioctpc	= ioct+ipc
kcps	= cpspch(ioctpc)

amp	linen	1, 0.01, p3, 1
$instr_Samploop(SolinaViolin)

; filter

kCutLFO		oscil	0.2, 0.3, giTri, -1
kResLFO		oscil	0.12, 0.26, giTri, -1
kCut		chnget "StringSynthCutoff"

kCut	= (kCut * 3000) + 200
kCut	= kCut + (kCut*kCutLFO)
kRes	= kResLFO + 0.25
kDist	= 0.3
a1	lpf18	a1, kCut, kRes, kDist

a1	= a1 * amp * iamp

