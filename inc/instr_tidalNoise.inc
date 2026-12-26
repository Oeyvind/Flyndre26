
;****************************************************************
; tidal noise instr
;****************************************************************
        instr 1100
        
        iamp            = 0.005
        irelease        = 3.5
        kamp            linenr  iamp, 1.5, irelease, 0.01
        kVariance       chnget  "TwsNoiseVariance"
        ; make 3 different mix envelopes, random based but interdependent on each other
        kenv1           rspline 0, 1, 0.2, 2 + kVariance
        kenv2           rspline 0, 1, 0.2, 3 + (kVariance*3)
        kenv2           = (kenv2 * (abs(1-kenv1))); + (kenv2 * 0.5)
        kenv3           = ((abs(1-kenv1)) + (abs(1-kenv2))+ (kenv1-kenv2)) * 0.5

        kenv4           rspline 0.3, 1, 0.3, 1  ; envelope for noise freq modulation 
        kNoiseFreq      chnget  "TwsNoiseFreq"
        kNoiseAmp       = 1 + (kNoiseFreq*0.00003)
        anoise          randh   kNoiseAmp, kNoiseFreq + (kNoiseFreq * kenv4 * kVariance)

        ; filtering for noice variance
        anoiseHi1       butterbp anoise*12, 1000, 300   ; 20
        anoiseLo1       butterbp anoise*15, 270, 80     ; 20
        anoiseHi2       butterbp anoise*30, 2500, 600   ; 45
        anoiseLo2       butterlp anoise*5, 500          ; 15
        anoiseHi3       butterbp anoise*7, 5000, 2000   ; 20
        anoiseLo3       butterbp anoise*12, 3500, 800   ; 25
        anoiseMix       = ((anoiseHi1 * kenv1) + \
                           (anoiseLo1 * (1-kenv1)) + \
                           (anoiseHi2 * kenv2) + \
                           (anoiseLo2 * (1-kenv2)) + \
                           (anoiseHi3 * kenv3) + \
                           (anoiseLo3 * (1-kenv3))  \
                          ) * kamp
;       anoiseMix       balance anoiseMix, anoise
        anoiseMix       = (anoiseMix * kVariance) + (anoise * (1-kVariance))
        chnmix          anoiseMix, "tidalNoiseL"
        chnmix          anoiseMix, "tidalNoiseR"

        endin

;****************************************************************

;****************************************************************
; sparkling bead wave
;****************************************************************
#include "inc/instr_beadwave.inc"


;****************************************************************
; tidal noise filter
;****************************************************************
        instr 1110

; adjustable parameters
        anoiseL         chnget "tidalNoiseL"
        anoiseR         chnget "tidalNoiseR"
        chnclear        "tidalNoiseL"
        chnclear        "tidalNoiseR"
        iamp            = 0.18
        irelease        = 3.5
        ;p3             = p3 + irelease
        kspeed          chnget "TwsFilterGlissSpeed"
        kfreq           chnget "TwsFilterBaseFreq"
        krange          chnget "TwsFilterGlissRange"
        krange1         = kfreq*semitone(krange)
        kbw             chnget "TwsFilterBw"
        kFqAmp          = 1 + (kfreq * 0.001)
        kamp            linenr  iamp, 1.5, irelease, 0.01
        kamp            = kamp * kFqAmp
        ifreqOct1       = 2.3           ; freq multiplicator for "octave-up-parallel" filters
        ifreqOct2       = ifreqOct1*2
        iBright         = 1.0           ; amp multiplicator for "octave-up-parallel" filters
        iBright1        = iBright/ifreqOct1
        iBright2        = iBright/ifreqOct2
; denorm
        aDenorm 	rand    giDenorm
        anoiseL  	= anoiseL + aDenorm
        anoiseR  	= anoiseR + aDenorm

; risset glissando filter
kfq1            oscil 1, kspeed, giSawDown, 0
kmp1            oscil 1, kspeed, giBellCurve, 0
kfreq1          = (kfq1*krange1)+kfreq-(kfreq*krange*0.03)
kamp1           = kamp * kmp1

kfq2            oscil 1, kspeed, giSawDown, 0.25
kmp2            oscil 1, kspeed, giBellCurve, 0.25
kfreq2          = (kfq2*krange1)+kfreq-(kfreq*krange*0.03)
kamp2           = kamp * kmp2

kfq3            oscil 1, kspeed, giSawDown, 0.5
kmp3            oscil 1, kspeed, giBellCurve, 0.5
kfreq3          = (kfq3*krange1)+kfreq-(kfreq*krange*0.03)
kamp3           = kamp * kmp3

kfq4            oscil 1, kspeed, giSawDown, 0.75
kmp4            oscil 1, kspeed, giBellCurve, 0.75
kfreq4          = (kfq4*krange1)+kfreq-(kfreq*krange*0.03)
kamp4           = kamp * kmp4

;channel one
a1L             reson anoiseL, kfreq1, kfreq1*kbw
a2L             reson anoiseL, kfreq2, kfreq2*kbw
a3L             reson anoiseL, kfreq3, kfreq3*kbw
a4L             reson anoiseL, kfreq4, kfreq4*kbw

a11L            reson anoiseL, kfreq1*ifreqOct1, kfreq1*kbw*ifreqOct1
a12L            reson anoiseL, kfreq2*ifreqOct1, kfreq2*kbw*ifreqOct1
a13L            reson anoiseL, kfreq3*ifreqOct1, kfreq3*kbw*ifreqOct1
a14L            reson anoiseL, kfreq4*ifreqOct1, kfreq4*kbw*ifreqOct1

a21L            reson anoiseL, kfreq1*ifreqOct2, kfreq1*kbw*ifreqOct2
a22L            reson anoiseL, kfreq2*ifreqOct2, kfreq2*kbw*ifreqOct2
a23L            reson anoiseL, kfreq3*ifreqOct2, kfreq3*kbw*ifreqOct2
a24L            reson anoiseL, kfreq4*ifreqOct2, kfreq4*kbw*ifreqOct2

a1L             = a1L * kamp1
a2L             = a2L * kamp2
a3L             = a3L * kamp3
a4L             = a4L * kamp4

a11L            = a11L * kamp1 * iBright1
a12L            = a12L * kamp2 * iBright1
a13L            = a13L * kamp3 * iBright1
a14L            = a14L * kamp4 * iBright1

a21L            = a21L * kamp1 * iBright2
a22L            = a22L * kamp2 * iBright2
a23L            = a23L * kamp3 * iBright2
a24L            = a24L * kamp4 * iBright2

; channel two
kfreq1a         = kfreq1 * 1.1
kfreq2a         = kfreq2 * 1.1
kfreq3a         = kfreq3 * 1.1
kfreq4a         = kfreq4 * 1.1
a1R             reson anoiseR, kfreq1a, kfreq1a*kbw
a2R             reson anoiseR, kfreq2a, kfreq2a*kbw
a3R             reson anoiseR, kfreq3a, kfreq3a*kbw
a4R             reson anoiseR, kfreq4a, kfreq4a*kbw

a11R            reson anoiseR, kfreq1a*ifreqOct1, kfreq1a*kbw*ifreqOct1
a12R            reson anoiseR, kfreq2a*ifreqOct1, kfreq2a*kbw*ifreqOct1
a13R            reson anoiseR, kfreq3a*ifreqOct1, kfreq3a*kbw*ifreqOct1
a14R            reson anoiseR, kfreq4a*ifreqOct1, kfreq4a*kbw*ifreqOct1

a21R            reson anoiseR, kfreq1a*ifreqOct2, kfreq1a*kbw*ifreqOct2
a22R            reson anoiseR, kfreq2a*ifreqOct2, kfreq2a*kbw*ifreqOct2
a23R            reson anoiseR, kfreq3a*ifreqOct2, kfreq3a*kbw*ifreqOct2
a24R            reson anoiseR, kfreq4a*ifreqOct2, kfreq4a*kbw*ifreqOct2

a1R             = a1R * kamp1
a2R             = a2R * kamp2
a3R             = a3R * kamp3
a4R             = a4R * kamp4

a11R            = a11R * kamp1 * iBright1
a12R            = a12R * kamp2 * iBright1
a13R            = a13R * kamp3 * iBright1
a14R            = a14R * kamp4 * iBright1

a21R            = a21R * kamp1 * iBright2
a22R            = a22R * kamp2 * iBright2
a23R            = a23R * kamp3 * iBright2
a24R            = a24R * kamp4 * iBright2


aLeft           = (a1L + a2L + a3L + a4L + \
                   a11L + a12L + a13L + a14L + \
                   a21L + a22L + a23L + a24L) * 0.001

aRight           = (a1R + a2R + a3R + a4R + \
                   a11R + a12R + a13R + a14R + \
                   a21R + a22R + a23R + a24R) * 0.001

; Remove some low end
aLeft           butterhp aLeft, 400
aLeft           atone aLeft, 550
aRight          butterhp aRight, 400
aRight		atone aRight, 550


;**********

        iVoiceGroup     = p4
#include "inc/VoiceGroup_aoutChn.inc"

        endin

;****************************************************************

