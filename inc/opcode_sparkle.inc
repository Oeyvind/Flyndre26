
; *************************************************
; the sparkle opcode generates a random trigger output at k-rate
; kresolution determines maximum number of clicks per second
; kprobability determines the probability of generating a click each kresolution period

opcode	Sparkle, kk, kk
	kprobability, kresolution	xin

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

	xout	ksig, krand
	endop	
; *************************************************

