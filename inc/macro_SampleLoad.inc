#define SampleLoad(A) #
; macro for samples loading
giVST_$A_G2	ftgen 	0,0,262144,1, "samples/StringSynths/$A_G2.wav", 0, 0, 0
giVST_$A_C3	ftgen 	0,0,262144,1, "samples/StringSynths/$A_C3.wav", 0, 0, 0
giVST_$A_F3	ftgen 	0,0,262144,1, "samples/StringSynths/$A_F3.wav", 0, 0, 0
giVST_$A_Bb3	ftgen 	0,0,262144,1, "samples/StringSynths/$A_Bb3.wav", 0, 0, 0
giVST_$A_Eb4	ftgen 	0,0,262144,1, "samples/StringSynths/$A_Eb4.wav", 0, 0, 0
giVST_$A_Ab4	ftgen 	0,0,262144,1, "samples/StringSynths/$A_Ab4.wav", 0, 0, 0
giVST_$A_C5	ftgen 	0,0,262144,1, "samples/StringSynths/$A_C5.wav", 0, 0, 0
giVST_$A_F5	ftgen 	0,0,262144,1, "samples/StringSynths/$A_F5.wav", 0, 0, 0

; samples key split
giVST_$A_Split	ftgen	0,0,128,-17, \
0, giVST_$A_G2,	\
46, giVST_$A_C3,	\
51, giVST_$A_F3,	\
56, giVST_$A_Bb3,	\
61, giVST_$A_Eb4,	\
66, giVST_$A_Ab4,	\
71, giVST_$A_C5,	\
75, giVST_$A_F5

giVST_$A_Orig	ftgen	0,0,128,-17, \
0, 97.993, 	\
46, 130.813,	\
51, 174.624,	\
56, 233.069,	\
61, 311.127,	\
66, 415.328,	\
71, 523.251,	\
75, 698.496

#
