#!/usr/bin/python3

import string, sys

if len(sys.argv) != 2:
    print("\n[!]  Uso: Python3 %s <i_value>\n")
    sys.exit(1)

i = int(sys.argv[1])

for v in string.ascii_uppercase + string.digits:
    value = (ord(v)<<i+1)%256^ord(v)
    print(f"{v}: {value}")
