
;******** Voice Group chn outputs *********

SVoiceGroup_aout1	sprintf "VoiceGroup%d_aout1", iVoiceGroup
SVoiceGroup_aout2	sprintf "VoiceGroup%d_aout2", iVoiceGroup

	chnmix		aLeft,  SVoiceGroup_aout1
	chnmix		aRight, SVoiceGroup_aout2

