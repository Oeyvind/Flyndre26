
; pitch
kfreq	= 440*semitone(iNote-64)

; grain source
ifna		= giFofVokBase
isndfq		= (sr/ftlen(ifna))		; calculation of orig speed
ilength		= (ftlen(ifna) / sr)		; table length in seconds
isndlen		= nsamp(ifna)/sr		; actual sound length (secs) loaded into table
isndlen		= isndlen * 0.99		; try to avoid empty grains at end of sound

; time pointer
kspeed		= 0.2*isndfq
kphs		phasor	kspeed
kphsDevAmt	= 0.005
iphsDev_rpw	= -0.4
kphsDev		rnd31	kphsDevAmt, iphsDev_rpw
kphs		= kphs + kphsDev
kphs		= kphs * (isndlen/ilength) 	; scale kphs so that it points only to the part of the table actually used to store audio

; fund, grain freq
kfund		= 24
ifujitAmt 	= 0.01			; grain freq jitter amount
kfuJit		jitter	p5*ifujitAmt, 5, 12
kfund		= kfund + kfuJit

; formant, grain transpose
kform		= kfreq * isndfq / 110	; 0 semitones is orig pitch
koct		= 0
kband		= 0 * kfund
kdur		= 3.5/kfund
kris		= 30*(kdur/100)
kdec		= 30*(kdur/100)

; various, normally not touched
iolaps		= 30
ifnb		= giSigmoRise
itotdur		= p3
igliss		= 0

a1		fof2	iamp, kfund, kform, koct, kband, kris, kdur, kdec, iolaps, ifna, ifnb, itotdur, kphs, igliss

