
#define PartikkelInstrCloud(A)#
; the $A argument distinguish between voices/instances of the instr
;***********
; basic parameters
	isamplelen1	= 524288
	iamp		= 0.6
	kcpsSample1	= sr/isamplelen1

	SvXAmp		= "v$AAmp"
	$readParm(kamp'SvXAmp)
	async 		= 0

; grain freq and transpose
	SvXGrRate	= "v$AGrRate"
	$readParm(kgrainfreq'SvXGrRate)

	SgrDist		= "grDist"
	$readParmOffsetDev(kdistribution'SgrDist)	; periodic or stochastic distribution of grains, 0 = periodic

	kdistribution	= kdistribution*kdistribution	; exponential

	SvXTransp	= "v$ATransp"
	$readParm(kwavTransp'SvXTransp)

	kwavfreq	= kwavTransp*kcpsSample1	; grain wave frequency
	SsweepTo	= "sweepTo"
	$readParm(kwavFqCenter'SsweepTo)		; grain wave frequency gravity center (for sweeps)
	kwavfreqcenter	= kwavFqCenter * kwavfreq	; relative to playback freq of grain
	kmagnetise	= 1 				; (not used) sweep direction (1 = towards center value, -1 = away from center value)
	SsweepTime	= "sweepTime"
	$readParmOffsetDev(ksweepduration'SsweepTime)		; frequency sweep duration (as fraction of grain duration)
	koffset		= 0				; frequency transposition (after center freq and sweep)

; grain shape
	kenv_attack	= giSigmoRise			; grain attack envelope table (must have extended guard point)
	kenv_decay	= giSigmoFall			; grain decay envelope table (must have extended guard point)
	SgrShape	= "grShape"
	$readParm(ksustain_amount'SgrShape)		; balance between enveloped time(attack+decay) and sustain level time, 0 = no time at sustain level

	SgrAttack	= "grAttack"
	$readParm(ka_d_ratio'SgrAttack)			; balance between attack time and decay time, 0 = zero attack time and full decay time

	SvXGrDur	= "v$AGrDur"
	$readParm(kGrainDur'SvXGrDur)			; grain duration, as multiple of grain frequency
	kduration	= (kGrainDur*1000)/kgrainfreq	; grain dur in milliseconds

; frequency modulation parameters and oscil

	SfmFreq	= "fmFreq"
	$readParm(kfmfq'SfmFreq)			; fm freq inside grain
	SfmIndx		= "fmIndx"
	$readParmOffsetDev(kfmindx'SfmIndx)			; fm index inside grain

	kfmindx		= kfmindx * (kfmfq*0.0001)
	ifmwave		= giSine
	awavfm		oscil	kfmindx, kfmfq, ifmwave	; audio input for frequency modulation inside grain
	awavFeed	chnget	"audioFeedback$A"
	awavFeed	= awavFeed * kfmindx * 10
	kFMselect	= (kfmfq < 1.0 ? 0 : 1)	; select oscillator or feedback modulation source, if frequency very low use feedback
	kFMselect	tonek	kFMselect, 1	; filter selector for smooth crossfade
	awavfm		= (awavfm * kFMselect) + (awavFeed * (1-kFMselect))
; noise FM
	SnoisFmIndx	= "noisFmIndx"
	$readParmOffsetDev(knFmIndx'SnoisFmIndx)			; noise fm index inside grain
	SnoisFmDistr	= "noisFmDistr"
	$readParm(knFmDist'SnoisFmDistr)		; noise fm distribution inside grain
	SnoisFmFreq	= "noisFmFreq"
	$readParm(knFmFreq'SnoisFmFreq)			; noise fm freq inside grain
;
	anoiseFM	rnd31	knFmIndx, knFmDist
	anoiseFM	butterlp anoiseFM, knFmFreq 
	awavfm		= awavfm + anoiseFM
	awavfm		limit	awavfm, -1, 1

; trainlet parameters
	icosine		= giCosine		; for trainlets
	ktrainamp	= 0 			; not used
	knumpartials	= 1
	kchroma		= 1
;
; panning
	kpan1		= 0			; not used
	kpan2		= 0			; as above
	kpan3		= 0			; ...
	kpan4		= 0			; ...
	kpan5		= 0			; ...
	kpan6		= 0			; ...
	kpan7		= 0			; ...
	kpan8		= 0			; ...

; masking
	igainmasks	= giGainMask		; gain masking table, amplitude for individual grains
	kgainmaskfrom	= 0;chnget	"not implemented"	; gain masking index start
	kgainmaskto	= 0;chnget	"not implemented"	; gain masking index end (loop point)
	ichannelmasks	= giChnMask				; channel masking table, pan for individual grains
	kchannelmaskfrom jspline 2, 0.2, 1			; channel masking index start
	kchannelmaskfrom = kchannelmaskfrom + 2
	kchannelmaskto	jspline 3, 0.1, 1			; channel masking index end (loop point), static 0 to 3 loop
	kchannelmaskto	= kchannelmaskto + 5
	SrandMask	= "randMask"
	$readParmOffsetDev(krandommask'SrandMask)			; random grain masking

; waveforms
	SwaveX		= "waveX"
	SwaveY		= "waveY"
	$readParmOffsetDev(kJoyX'SwaveX)
	$readParmOffsetDev(kJoyY'SwaveY)
	kwgain1		limit sqrt((1-kJoyY)*(1-kJoyX)), 0, 1
	kwgain2		limit sqrt((1-kJoyY)*kJoyX), 0, 1
	kwgain3		limit sqrt((1-kJoyX)*kJoyY), 0, 1
	kwgain4		limit sqrt(kJoyX*kJoyY), 0, 1
;	printks		"joy values %f %f %f %f %n", 1, kwgain1, kwgain2, kwgain3, kwgain4
	kwaveform1	chnget "particleWave1"		; audio waveform inside each grain
	kwaveform2	chnget "particleWave2"		; waveform 2
	kwaveform3	chnget "particleWave3"		; waveform 3
	kwaveform4	chnget "particleWave4"		; waveform 4
	kwavegain1	= kwgain1 * (1-ktrainamp)	; gain (mix) for waveform 1, crossfade with trainlet
	kwavegain2	= kwgain2 * (1-ktrainamp)	; gain (mix) for waveform 2
	kwavegain3	= kwgain3 * (1-ktrainamp)	; gain (mix) for waveform 3
	kwavegain4	= kwgain4 * (1-ktrainamp)	; gain (mix) for waveform 4

; time
	Stimepos	= "timepos"
	$readParm(ksamplepos'Stimepos)			; start position for reading grain waveform
	StLfoFq	= "tLfoFq"
	$readParm(kTimeLfoFreq'StLfoFq)			; LFO freq for timepos modulation
	StLfoAmt	= "tLfoAmt"
	$readParmOffsetDev(kTimeLfoAmt'StLfoAmt)			; LFO amount for timepos modulation
	kTimeLfo	oscil	kTimeLfoAmt, kTimeLfoFreq, giTri
	ksamplepos	= ksamplepos + kTimeLfo
	ksamplepos	tonek	ksamplepos, 3
	asamplepos	interp	ksamplepos

	knoloop		= 1			; if knoloop = 1, the waveform within a grain does not loop
	imax_grains	= 100			; max number of grains per k-period

;***********

a1, a2, a3, a4	partikkel kdistribution, async, \
kenv_attack, kenv_decay, ksustain_amount, ka_d_ratio, \
kamp, kgrainfreq, kduration, \
kwavfreq, kwavfreqcenter, kmagnetise, ksweepduration, awavfm, koffset, \
icosine, ktrainamp, knumpartials, kchroma, \
igainmasks, kgainmaskfrom, kgainmaskto, \
ichannelmasks, kchannelmaskfrom, kchannelmaskto, \
kpan1, kpan2, kpan3, kpan4, kpan5, kpan6, kpan7, kpan8, \
krandommask, \
kwaveform1, kwavegain1, kwaveform2, kwavegain2, kwaveform3, kwavegain3, kwaveform4, kwavegain4, \
asamplepos, knoloop, imax_grains

amono	= a1+a2+a3+a4
chnset	amono, "audioFeedback$A"		; audio feedback for fm

a1	= a1 * iamp
a2	= a2 * iamp
a3	= a3 * iamp
a4	= a4 * iamp

chnmix	a1, "partikkelOut1"
chnmix	a2, "partikkelOut2"
chnmix	a3, "partikkelOut3"
chnmix	a4, "partikkelOut4"
;outs a1 + a3, a2 + a4

#

; (end of macro definition)