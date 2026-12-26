
; fof monosynth include
kanimate	= 0.0
kanimAdd 	limit kanimate-0.5, 0, 0.5
kanimAdd2	limit kanimate * 10, 0, 0.25
kanimAmp	= 1 + kanimate*0.35 + kanimAdd2

irndPhs		= rnd(1)
irndPhs1	= rnd(1)
irndPhs2	= rnd(1)
irndPhs3	= rnd(1)
kfund	= kcps
kLFO	oscil	kanimate, 0.14+(irndPhs*0.1), giTri, irndPhs
kform	= (kcps * 3) + (kcps*5*kLFO)
kLFO3	oscil	kanimate, 0.21+(irndPhs3*0.1), giTri, irndPhs3
koct	= ((kLFO3 + 1) * 0.2 * kanimate) + kanimAdd + 0.5
kLFO1	oscil	kanimate, 0.24+(irndPhs1*0.1), giSine, irndPhs1
kband1	= kcps*0.8
kband	= ((kLFO*kband1) + kband1 + (kcps*0.1)) * kanimate
kdur	= 1/kfund * 1.4
kris	= kdur * 0.05
kdec	= kdur * 0.2
iolaps	= 100
	; sort of band limited square
	ifna		= giSine;quareBand750
;	ifna		= (icps > 300 ? giSquareBand1300 : ifna)
;	ifna		= (icps > 600 ? giSquareBand2400 : ifna)
ifnb	= giSigmoRise
itotdur	= p3
kphs	= 0
kLFO2	oscil kanimate, 0.17+(irndPhs2*0.1), giTri, irndPhs2
kgliss	= kLFO2*2
afof	fof2	iamp*kanimAmp, kfund, kform, koct, kband, kris, kdur, kdec, iolaps, ifna, ifnb, itotdur, kphs, kgliss

