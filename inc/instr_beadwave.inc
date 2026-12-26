
;********************************************
	instr 1102

;make a wave of bumping beads, or sparkling ticks

iamp		= ampdbfs(p4)
kamp		= iamp * 0.012
iMaxBeads	= p5
iGrainDur	= p6
iDensity	= p7
iDamp		= p8
ifreq1		= p9 ; 700	; 150 - 6000
ifreq2		= p10 ; 1250	; 250 - 7500
ifreq3		= p11 ; 2000	; 350 - 9000
iFreqDev	= 0.15 	; 0.05 - 0.25


; bead density envelope
iDensity1	= 0.01 * iDensity	; 0.001 - 0.5
iAttackSlope	= 7
iAttackRatio	= 0.2
iDensity2 	= 0.7 * iDensity
iDecaySlope	= -8
iDensity3	= (1-iDamp) * iDensity2


; calculated parameters
iAttackTime	= p3 * iAttackRatio
iAttackTime	= (iAttackTime > 0.6 ? 0.6 : iAttackTime)
iDecayTime	= p3 - iAttackTime
kprobability	transeg iDensity1, iAttackTime, iAttackSlope, iDensity2, iDecayTime, iDecaySlope, iDensity3
kresolution 	= 1/iMaxBeads

; generate beads/sparkling trigger
;ksig,krand	Sparkle	kprob, iresolution
	kmetro	metro	1/kresolution
	if kmetro == 0 goto skip

	idist	= 0.5			; triangular random distribution
	krand	rnd31	1, idist

skip:
	kthresh	= 1 - kprobability	; threshold for generating a trigger signal is inverse propotional to kprobability
	kplus	trigger	krand, kthresh, 0
	kneg	trigger krand, -kthresh, 1
	kneg	= kneg * -1
	ksig	= kplus + kneg


; single bead parameters
iMinDur		= 0.01
iDurDeviation	= 0.40 * iGrainDur
krandDur	rnd31	iDurDeviation, 1
kpDur		= iMinDur + abs(krandDur)
krandFQ		rnd31	1, 1
kfreq		= (krandFQ < 0.4 ? ifreq1 : ifreq2)
kfreq		= (krandFQ > 0.3 ? ifreq3 : kfreq)
kfreq		= kfreq + (kfreq*krand*iFreqDev)
krandAmp	rnd31	0.6,1
kAmpRand	= kamp * (abs(krandAmp)+0.4)

; generate single bead events
ktrig	= (ksig != 0 ? 1 : 0)
if ktrig == 0 kgoto end
instrNum	= 1103
event	"i", instrNum, 0, kpDur, kAmpRand, kfreq

end:
endin
;********************************************

;********************************************
; single bead instr
;******************************************** 
	instr 1103

; hvis p3 < 0.05 mye høyere amp
; hvis p3 > 0.15 mye lavere amp
; sjekk tidalFilter om høye frekvenser kommer gjennom

iamp		= p4
ifreq		= p5
iampFqMod	table	ifreq, giBeadFreqAmpAdjust
iamp		= iamp * iampFqMod
iRandBW		rnd31 0.1, 1
iRandBW		= iRandBW + 0.1
ibw		= ifreq * (iRandBW + 0.04)
iAttack 	= 0.5/p5
iMaxAttack	= p3 * 0.4 
iAttack 	limit	iAttack, 0.000001, iMaxAttack
amp		expsega	0.000001, iAttack, iamp, p3-iAttack, 0.000001
ipan		= rnd(1)

anoise	rnd31 1, 1
adenorm	= anoise * giDenorm
anoise	= (anoise * amp) + adenorm
afilt1	resonz anoise, ifreq, ibw
afilt2	resonr anoise, ifreq, ibw ; , 10, 0.3
a1	= (afilt1+afilt2)*0.05; , anoise

iDelaySend	rnd31	0.5, -0.3
iDelaySend	= abs(iDelaySend)
	chnmix 	a1*ipan, "tidalNoiseL"
	chnmix 	a1*(1-ipan), "tidalNoiseR"
	chnmix 	a1*iDelaySend, "beadWaveDelay"

endin
;********************************************


; **************************************
; delay for bead wave
; **************************************

	instr 1104

	a1		chnget "beadWaveDelay"
			chnclear "beadWaveDelay"

	iDelayAmp	= 0.8
	a1		= a1 * iDelayAmp

	iTimeDev	= 0.2	; max 0.5, recommended 0.1

imTime1		= 0.4
imTime2		= 0.7
imTime3		= 0.9
imTime4		= 1.05
imTime5		= 1.15
imGain1		= 1.0
imGain2		= 0.6
imGain3		= 0.3
imGain4		= 0.15
imGain5		= 0.06

amTime1		oscil	imTime1*iTimeDev, 0.10, giTri
amTime2		oscil	imTime2*iTimeDev, 0.13, giTri
amTime3		oscil	imTime3*iTimeDev, 0.15, giTri
amTime4		oscil	imTime4*iTimeDev, 0.17, giTri
amTime5		oscil	imTime5*iTimeDev, 0.07, giTri

amTime1		= imTime1 + amTime1
amTime2		= imTime2 + amTime2
amTime3		= imTime3 + amTime3
amTime4		= imTime4 + amTime4
amTime5		= imTime5 + amTime5

aline1		delayr	1.8
		a1d1	deltapi	amTime1
		a1d2	deltapi	amTime2
		a1d3	deltapi	amTime3
		a1d4	deltapi	amTime4
		a1d5	deltapi	amTime5
		aDly1	mac imGain1, a1d1, imGain2, a1d2, imGain3, a1d3, imGain4, a1d4, imGain5, a1d5
		aDly1	butterlp aDly1, 6000
		delayw	a1 + (aDly1 * 0.05)

aline2		delayr	2.5
		imTime6	= 1.6
		amTime6	oscil	imTime6*iTimeDev, 0.11, giTri
		amTime6	= imTime6 + amTime6
		a11d	deltapi	amTime6
		a11d	butterlp a11d, 4000
		delayw	(aDly1*0.3) + (a11d*0.1)


a1		= (aDly1 + a11d)

		chnmix	a1, "tidalNoiseL"
		chnmix	a1, "tidalNoiseR"

		endin

;********************************************
