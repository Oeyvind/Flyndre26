
; *******************
;Vibes Samples
; *******************
giVibSoft_F2    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibSoft_F2.wav",  0,  0,  0
giVibSoft_Bb2   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibSoft_Bb2.wav",  0,  0,  0
giVibSoft_Eb3   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibSoft_Eb3.wav",  0,  0,  0
giVibSoft_Ab3   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibSoft_Ab3.wav",  0,  0,  0
giVibSoft_Db4   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibSoft_Db4.wav",  0,  0,  0
giVibSoft_Gb4   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibSoft_Gb4.wav",  0,  0,  0
giVibSoft_Db5   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibSoft_Db5.wav",  0,  0,  0

giVibMed_F2     ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibMed_F2.wav",  0,  0,  0
giVibMed_Bb2    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibMed_Bb2.wav",  0,  0,  0
giVibMed_Eb3    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibMed_Eb3.wav",  0,  0,  0
giVibMed_Ab3    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibMed_Ab3.wav",  0,  0,  0
giVibMed_Db4    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibMed_Db4.wav",  0,  0,  0
giVibMed_Gb4    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibMed_Gb4.wav",  0,  0,  0
giVibMed_Db5    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibMed_Db5.wav",  0,  0,  0

giVibHard_F2    ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibHard_F2.wav",  0,  0,  0
giVibHard_Bb2   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibHard_Bb2.wav",  0,  0,  0
giVibHard_Eb3   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibHard_Eb3.wav",  0,  0,  0
giVibHard_Ab3   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibHard_Ab3.wav",  0,  0,  0
giVibHard_Db4   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibHard_Db4.wav",  0,  0,  0
giVibHard_Gb4   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibHard_Gb4.wav",  0,  0,  0
giVibHard_Db5   ftgen   0, 0, 0, 1, "samples/singlenotes/BlueVibHard_Db5.wav",  0,  0,  0


; original cps for each sample 
giVibOrig       ftgen   0, 0, 512, -17, \
0,              174.609,        \
giVibMed_F2,    174.609,        \
giVibMed_Bb2,   233.069,        \
giVibMed_Eb3,   311.127,        \
giVibMed_Ab3,   415.293,        \
giVibMed_Db4,   554.334,        \
giVibMed_Gb4,   739.989,        \
giVibMed_Db5,   1108.668

; sample select, keyboard split
giVibKeySplitSoft       ftgen   0, 0, 128, -17, \
0,      giVibSoft_F2,   \
56,     giVibSoft_Bb2,  \
61,     giVibSoft_Eb3,  \
66,     giVibSoft_Ab3,  \
71,     giVibSoft_Db4,  \
76,     giVibSoft_Gb4,  \
81,     giVibSoft_Db5

giVibKeySplitMed        ftgen   0, 0, 128, -17, \
0,      giVibMed_F2,    \
56,     giVibMed_Bb2,   \
61,     giVibMed_Eb3,   \
66,     giVibMed_Ab3,   \
71,     giVibMed_Db4,   \
76,     giVibMed_Gb4,   \
81,     giVibMed_Db5

giVibKeySplitHard       ftgen   0, 0, 128, -17, \
0,      giVibHard_F2,   \
56,     giVibHard_Bb2,  \
61,     giVibHard_Eb3,  \
66,     giVibHard_Ab3,  \
71,     giVibHard_Db4,  \
76,     giVibHard_Gb4,  \
81,     giVibHard_Db5

; velocity switch, choose which keysplit ftable to use
giVibVelocitySplit      ftgen  0, 0, 128, -17, \
0,      giVibKeySplitSoft,      \
50,     giVibKeySplitMed,       \
100,    giVibKeySplitHard

; filtering, dependend on velocity split
; table indexed by velocity value
; values in this table represent overtone series of fundamental to be filtered 
; (starting at value zero for fundamental freq)
; format: fund index fund zero
giVibVelocityFilt  ftgen   0, 128, -5,  \ 
10,     50,     50,     0,      \
2,      50,     50,     0,      \
2,      28,     50      


