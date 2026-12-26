
; declare chn channels for a voice group
	SVoiceGroup_aout1	sprintf "VoiceGroup%d_aout1", iVoiceGroup
	SVoiceGroup_aout2	sprintf "VoiceGroup%d_aout2", iVoiceGroup
	SVoiceGroup_Level	sprintf "VoiceGroup%d_Level", iVoiceGroup
	SVoiceGroup_ReverbSend	sprintf "VoiceGroup%d_ReverbSend", iVoiceGroup
	SVoiceGroup_pitchBend	sprintf "VoiceGroup%d_pitchBend", iVoiceGroup
	chn_a			SVoiceGroup_aout1, 3
	chn_a			SVoiceGroup_aout1, 3
	chn_k 			SVoiceGroup_Level, 3
	chn_k 			SVoiceGroup_ReverbSend, 3
	chn_k 			SVoiceGroup_pitchBend, 3

; write default values to control channels
	iDefPitchBend		= 1
	chnset			iDefPitchBend, SVoiceGroup_pitchBend
