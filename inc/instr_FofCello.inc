
; note overlap
;p3 = p3 + 0.2

; main envelope
iatkT		= 0.8
idecT		= 1
isusL		= 0.6
irelT		= 0.7
xtratim		irelT	; extend note duration to include release segment (score initiated events)
amp		madsr	iatkT, idecT, isusL, irelT
amp		= amp * iamp


; grain source
;ifna		= gi_Cello
ifna		table	iNote, giMT_Cello_Split
iorig		table	iNote, giMT_Cello_Orig


;isndfq		= (sr/ftlen(ifna))		; calculation of orig speed
ilength		= (ftlen(ifna) / sr)		; table length in seconds
isndlen		= nsamp(ifna)/sr		; actual sound length (secs) loaded into table
isndlen		= isndlen * 0.99		; try to avoid empty grains at end of sound

; time pointer
kspeed		= 0.3;*isndfq
kphs		oscil	0.4, kspeed, giTri	; timepoint lfo
kphs		= kphs + 0.5			; lfo offset 

;iRstart		rnd31 0.5, 1
;iRstart		= abs(iRstart)
;kphs		= (kphs*(1-iRstart)) + iRstart
kphsDevAmt	= 0.002
iphsDev_rpw	= -0.66
kphsDev		rnd31	kphsDevAmt, iphsDev_rpw
kphs		= kphs + kphsDev
kphs		= kphs * (isndlen/ilength) 	; scale kphs so that it points only to the part of the table actually used to store audio


; fund, grain freq
ifund		= 34
kfund		= ifund
ifujitAmt 	= 0.15			; grain freq jitter amount
kfuJit		jitter	ifund*ifujitAmt, 5, 12
kfund		= kfund + kfuJit

; formant, grain transpose
kform		= icps / (iorig*8)
ifojitAmt 	= 0.003			; grain transpose jitter amount
kfoJit		jitter	kform*ifojitAmt, 5, 12
kform		= kform + kfoJit
koct		= 0
kband		= 0;0.05 * kfund
kdur		= 2.5/kfund
kris		= 40*(kdur/100)
kdec		= 40*(kdur/100)

; various, normally not touched
iolaps		= 30
ifnb		= giSigmoRise
itotdur		= p3
igliss		= 0

a1		fof2	amp, kfund, kform, koct, kband, kris, kdur, kdec, iolaps, ifna, ifnb, itotdur, kphs, igliss
