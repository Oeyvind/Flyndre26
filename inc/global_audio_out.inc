
;****************************************************************
; dry out, stereo
;****************************************************************
	instr 9999

	; read audio from chn audio master out channels
	a1	chnget	"MasterOutLeft"
	a2	chnget	"MasterOutRight"

	kMasterLevel	chnget	"MasterLevel"

	; take off some high end, as the speaker system for Flyndra might distort above 10 k
	a1	butterlp	a1, 7000
	a2	butterlp	a2, 7000

	; apply master amplitude scaling
	a1	= a1 * kMasterLevel * 0dbfs * giMasterVolScale
	a2	= a2 * kMasterLevel * 0dbfs * giMasterVolScale

	; limiter
	a1	clip	a1, 0, 32000, 0.75
	a2	clip	a2, 0, 32000, 0.75

	; audio out
	outs	a1, a2

	; audio write to disk
	;iFormat = 14
	;fout	"demofile.wav", iFormat, a1, a2

	; clear chn channels used for mixing (other chn channels are used in overwrite mode, and does not need to be cleared)
	chnclear	"MasterOutLeft"
	chnclear	"MasterOutRight"
	chnclear	"AuxReverbSend"
	endin

;****************************************************************
