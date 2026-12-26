
; read a standard set of Voice Group chn channels
SVoiceGroup_pitchBend	sprintf "VoiceGroup%d_pitchBend", iVoiceGroup
	kbend		chnget 	SVoiceGroup_pitchBend
	kcps		= kbend * icps
