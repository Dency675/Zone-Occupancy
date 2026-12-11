# Sensor Processing — Test Record

**Project:** Zone Occupancy Detection System  
**Device:** Raspberry Pi 1  
**Test component:** Sensor processing module  
**Test date:** 10 December 2026

## Test cases

| Test | Input | Expected output | Result |
|---|---|---|---|
| No detection | PIR=False, IR=False | EMPTY | PASS |
| PIR only | PIR=True, IR=False | PIR_ONLY | PASS |
| IR only | PIR=False, IR=True | IR_ONLY | PASS |
| Both detected | PIR=True, IR=True | BOTH_CONFIRMING | PASS |
| Sustained detection | Both remain True for 3 seconds | SUSTAINED_DETECTION | PASS |
| Detection reset | Both detected, then cleared | Confirmation resets | PASS |

## Summary

All six sensor-processing tests passed. The processing module correctly identifies the four sensor combinations and applies the three-second sustained-detection rule
