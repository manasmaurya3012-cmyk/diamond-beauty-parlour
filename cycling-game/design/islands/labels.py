
head(1,'Sunehri Beach','beach, ghar, palm ke ped',-1030,1720)
head(2,'Kesar Bay Airport','runway, terminal',560,1790)
head(3,'Kesar City','downtown, sabse bada',-1070,170)
head(4,'Nilam Port','port aur business towers',1090,120)
head(5,'Rangoli Park','park aur bada jhoola',-1050,-660)
head(6,'Motia Marina','marina aur lighthouse',-60,-2235)
PO,HO,FI,PE,GA='#1f4fa3','#d0202e','#c65a11','#2b7a3d','#5b4a8a'
for x,y,t,f in [(143,173,'P',PO),(200,290,'+',HO),(-60,-240,'P',PO),(139,286,'F',FI),(-500,-110,'G',PE),(-390,-560,'S',GA),(1180,-330,'P',PO),(1180,-450,'+',HO),(1066,-450,'F',FI),(1066,-1180,'G',PE),(880,-1180,'S',GA),(-1027,640,'G',PE),(-705,1010,'S',GA),(640,1280,'G',PE),(-200,-1700,'G',PE)]:
    if (x,y)!=(-60,-240): pin(x,y,t,f)
lab('Lantern Pier',-1270,700,34,36)
lab('Harbour Eye (sunset view)',*EY,-128,-30); lab('Container port',560,-1500)
lab('Business towers',820,-870); lab('Rangoli Wheel',-600,-1290,92,-34); lab('Lake',-800,-1110); lab('Diya Lighthouse',*LI,-20,-34)
lab('Yacht docks',-330,-1890,-80,44); lab('Stadium',1066,-215,-110,-20); lab('Lantern Market',940,-337,-140,-14)
lab('City Heliport',*HL,52,-34); lab('Kesar Tower',-280,230,-85,-24); lab('Arch Park',-10,-118); lab('Bank',18,665,0,0,fs=12); lab('School',262,325,fs=12); lab('Car showroom',160,512,30,14,fs=12,dot=0)
lab('Jyoti Bridge (800 m)',440,-394,0,30,bg='#ffe3b8',dot=0); lab('Sunehri Bridge',-545,745,-6,-24,bg='#ffe3b8',fs=13,dot=0); lab('Udaan Bridge',445,1150,66,0,bg='#ffe3b8',fs=13,dot=0); lab('Rangoli Bridge',-655,-720,76,0,bg='#ffe3b8',fs=13,dot=0); lab('Motia Bridge',-350,-1520,70,-6,bg='#ffe3b8',fs=13,dot=0); lab('Nilam Bridge',260,-1735,0,26,bg='#ffe3b8',fs=13,dot=0)
x0,y0=1000,1720
A(f'<rect x="{W_-262}" y="588" width="246" height="236" rx="12" fill="#14202c" fill-opacity=".9"/>')
for i,(t,f,n) in enumerate([('M','#d6204e','Metro (11 station)'),('P',PO,'Police'),('+',HO,'Hospital'),('F',FI,'Fire station'),('G',PE,'Petrol pump'),('S',GA,'Garage')]): A(f'<circle cx="{W_-236}" cy="{618+i*35}" r="11" fill="{f}" stroke="#fff" stroke-width="2"/><text x="{W_-236}" y="{623+i*35}" font-size="13" font-weight="800" text-anchor="middle" fill="#fff">{t}</text><text x="{W_-214}" y="{623.5+i*35}" font-size="16" fill="#fff">{n}</text>')
