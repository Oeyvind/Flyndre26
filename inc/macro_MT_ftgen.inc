
#define MTload(A) #
; mellotron, macro for samples loading
giMT_$A_G2	ftgen 	0,0,262144,1, "samples/mellotron/$A G2.wav", 0, 0, 0
giMT_$A_C3	ftgen 	0,0,262144,1, "samples/mellotron/$A C3.wav", 0, 0, 0
giMT_$A_F3	ftgen 	0,0,262144,1, "samples/mellotron/$A F3.wav", 0, 0, 0
giMT_$A_Bb3	ftgen 	0,0,262144,1, "samples/mellotron/$A Bb3.wav", 0, 0, 0
giMT_$A_Eb4	ftgen 	0,0,262144,1, "samples/mellotron/$A Eb4.wav", 0, 0, 0
giMT_$A_Ab4	ftgen 	0,0,262144,1, "samples/mellotron/$A Ab4.wav", 0, 0, 0
giMT_$A_C5	ftgen 	0,0,262144,1, "samples/mellotron/$A C5.wav", 0, 0, 0
giMT_$A_F5	ftgen 	0,0,262144,1, "samples/mellotron/$A F5.wav", 0, 0, 0

; mellotron key split
giMT_$A_Split	ftgen	0,0,128,-17, \
0, giMT_$A_G2,	\
46, giMT_$A_C3,	\
51, giMT_$A_F3,	\
56, giMT_$A_Bb3,	\
61, giMT_$A_Eb4,	\
66, giMT_$A_Ab4,	\
71, giMT_$A_C5,	\
75, giMT_$A_F5

giMT_$A_Orig	ftgen	0,0,128,-17, \
0, 97.993, 	\
46, 130.813,	\
51, 174.624,	\
56, 233.069,	\
61, 311.127,	\
66, 415.328,	\
71, 523.251,	\
75, 698.496

#
