(synthetic example NC — not a real production program)
O2001
(TOOL LIST DEMO)
(T01 10mm endmill)
T01 M06
S2000 M03
G0 X0 Y0 Z50
G1 Z-2 F200
G0 Z50
(T02 6mm drill)
T02 M06
G81 Z-15 R2 F100
G80
; T03 chamfer mill
T03 M06
G0 Z50
M30
