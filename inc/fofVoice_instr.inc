;fof formant synthesis for CounTenor/alto/tenor/bass, 
; vowels a-e-i-o-u
; Oeyvind Brandtsegg 2002

kdenorm		rand	giDenorm

kfreq		= kfreq + kdenorm
;kfreq          tonek   kfreq, 5        ; smoothing, portamento
kfreq           port    kfreq, .02, -1  ; smoothing, portamento
;kformDev       rspline -0.4, 0.4, 0.4, 1;, giTri
kformDev        oscil   0.4, 0.5, giTri
kfrom           = kform + kformDev
kform		= kform + kdenorm
kform           tonek   kform, 1, 1     ; smoothing of wowel changes    
kform           limit   kform, 0, 4

kband           oscil   0.3, 0.3, giTri
kband           = kband + 1.4

kris            oscil   0.002, 0.36, giTri
kris            = kris + 0.004

kvibfLFO	oscil	0.5, 0.2, giTri
kvibf           = 2.9 + kvibfLFO
kvamp           = 0.003

kamp1   tableikt        kform, giFofAmp1Alto
kamp2   tableikt        kform, giFofAmp2Alto
kamp3   tableikt        kform, giFofAmp3Alto
kamp4   tableikt        kform, giFofAmp4Alto
kamp5   tableikt        kform, giFofAmp5Alto

kamp1   = ampdb(kamp + kamp1)
kamp2   = ampdb(kamp + kamp2)
kamp3   = ampdb(kamp + kamp3)
kamp4   = ampdb(kamp + kamp4)
kamp5   = ampdb(kamp + kamp5)

kamp1	= kamp1 + kdenorm
kamp2	= kamp2 + kdenorm
kamp3	= kamp3 + kdenorm
kamp4	= kamp4 + kdenorm
kamp5	= kamp5 + kdenorm

kamp1   tonek kamp1, 2, 1               ; smoothing
kamp2   tonek kamp2, 2, 1               ; smoothing
kamp3   tonek kamp3, 2, 1               ; smoothing
kamp4   tonek kamp4, 2, 1               ; smoothing
kamp5   tonek kamp5, 2, 1               ; smoothing


kform1  tableikt        kform, giFofFormant1Alto
kform2  tableikt        kform, giFofFormant2Alto
kform3  tableikt        kform, giFofFormant3Alto
kform4  tableikt        kform, giFofFormant4Alto
kform5  tableikt        kform, giFofFormant5Alto

kform1	= kform1 + kdenorm
kform2	= kform2 + kdenorm
kform3	= kform3 + kdenorm
kform4	= kform4 + kdenorm
kform5	= kform5 + kdenorm

kform1  tonek kform1, 2, 1              ; smoothing
kform2  tonek kform2, 2, 1              ; smoothing
kform3  tonek kform3, 2, 1              ; smoothing
kform4  tonek kform4, 2, 1              ; smoothing
kform5  tonek kform5, 2, 1              ; smoothing


kband1  tableikt        kform, giFofBw1Alto
kband2  tableikt        kform, giFofBw2Alto
kband3  tableikt        kform, giFofBw3Alto
kband4  tableikt        kform, giFofBw4Alto
kband5  tableikt        kform, giFofBw5Alto

kband1 	= kband1 + kdenorm
kband2 	= kband2 + kdenorm
kband3 	= kband3 + kdenorm
kband4 	= kband4 + kdenorm
kband5 	= kband5 + kdenorm

kband1  tonek kband1, 2, 1              ; smoothing
kband2  tonek kband2, 2, 1              ; smoothing
kband3  tonek kband3, 2, 1              ; smoothing
kband4  tonek kband4, 2, 1              ; smoothing
kband5  tonek kband5, 2, 1              ; smoothing

kband1  = kband1 * kband
kband2  = kband2 * kband
kband3  = kband3 * kband
kband4  = kband4 * kband
kband5  = kband5 * kband


koct    = 0
iolaps  = 1000
ifna    = 1
ifnb    = 2
ileng   = p3

kvib    oscil   kvamp, kvibf, giSine
kvib    = (kvib) + 1                    ; scale and offset
kfreq	= kfreq * kvib

kdur = 0.010 ; 0.012
; duration switch
kDurSwitch = (kamp > 1.0 ? 1 : 0.01) 
kdur	= kdur * kDurSwitch


; hack for keeping fof opcode alive for more than x hours, 
; by reinitializing the opcode periodically
kTime	init 0
if kTime < 600 goto fofCode
reinit fofCode
fofCode:
kTime 	timeinsts

a1       fof  kamp1, kfreq, kform1, koct, kband1, kris, kdur, .007, iolaps, giSine, giSigmoRise, ileng
a2       fof  kamp2, kfreq, kform2, koct, kband2, kris, kdur, .007, iolaps, giSine, giSigmoRise, ileng
a3       fof  kamp3, kfreq, kform3, koct, kband3, kris, kdur, .007, iolaps, giSine, giSigmoRise, ileng
a4       fof  kamp4, kfreq, kform4, koct, kband4, kris, kdur, .007, iolaps, giSine, giSigmoRise, ileng
a5       fof  kamp5, kfreq, kform5, koct, kband5, kris, kdur, .007, iolaps, giSine, giSigmoRise, ileng

rireturn

aout     sum  a1, a2, a3, a4, a5
;aout   butterhp aout, kfreq*2
	denorm	aout
aout   atone   aout, 600       ; make a lighter, thinner sound
kamp    linsegr 0, 0.05, 1, 0.3, 0.5, 0.3, 0

aout    = aout * kamp * iAmpScale
	denorm	aout