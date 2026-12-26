
;****************************************************************
; write audio to disk
;****************************************************************
	instr 9998

	iNotUsed	= p4
	SfileName	strget p5	

	; read audio from chn audio master out channels
	a1	chnget	"MasterOutLeft"
	a2	chnget	"MasterOutRight"

	kMasterLevel	chnget	"MasterLevel"

	; apply master amplitude scaling
	a1	= a1 * kMasterLevel * 0dbfs
	a2	= a2 * kMasterLevel * 0dbfs

	; audio write to disk
	iFormat = 14
	fout	SfileName, iFormat, a1, a2

	ktime	timeinsts
	if ktime > 59 goto close
	goto end
close:
	reinit close
	ficlose	SfileName
	turnoff
end:

	endin

;****************************************************************
