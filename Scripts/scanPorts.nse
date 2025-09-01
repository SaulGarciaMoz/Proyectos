-- scanPorts.nse

description = [[
  Este script realiza un escaneo de puertos con opciones personalizadas:
  - Escanea todos los puertos (-p-).
  - Solo muestra puertos abiertos (-open).
  - Utiliza el escaneo SYN (-sS).
  - Establece una tasa mínima de 5000 paquetes por segundo (--min-rate 5000).
  - No realiza resolución DNS (-n).
  - No realiza ping al host (-Pn).
  - Guarda la salida en un archivo de texto (-oN Ports).
]]

license = "Same as Nmap"

categories = {"discovery"}

rule = function(host)
  return true  
end

-- Función principal
action = function(host)
  -- Comando Nmap
  local nmap_cmd = "nmap -p- --open -sS --min-rate 5000 -n -Pn " .. host.ip .. " -oN Ports"
  
  -- Ejecutar el comando
  local result = os.execute(nmap_cmd)

  -- Verificar ejecución
  if result then
    print("Escaneo realizado correctamente. Los resultados han sido guardados en 'Ports'.")
  else
    print("Hubo un error al ejecutar el escaneo.")
  end
end

