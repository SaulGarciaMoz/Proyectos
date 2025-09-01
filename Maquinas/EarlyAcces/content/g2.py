#!/usr/bin/python3

from itertools import product
import string

p1 = product(string.ascii_uppercase + string.digits, repeat=3) # impares
p1 = [ "".join(i) for i in p1 ]

p2 = product(string.ascii_uppercase + string.digits, repeat=2) # pares
p2 = [ "".join(i) for i in p2 ]

for x in p1:
    for y in p2:
        if sum(bytearray(x.encode())) == sum(bytearray(y.encode())):
            print(x[0] + y[0] + x[1] + y[1] + x[2])

