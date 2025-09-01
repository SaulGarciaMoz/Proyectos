#!/bin/bash
# Count number of characters in a variable:
#     echo $variable | wc -c

# Variable to encode
var="nef892na9s1p9asn2aJs71nIsm"

for counter in {1..40}
do
    if [ $counter -eq 35 ]; then
        variable=$(echo -n $var | base64 | wc -c)
        echo "Número de caracteres en la 35ª iteración: $variable"
    fi
    var=$(echo $var | base64)
done

