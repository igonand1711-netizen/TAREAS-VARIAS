import argparse
import subprocess
import sys
import os
import platform

def comprobar_host(ip):

    sistema = platform.system()

    if sistema == "Windows":

        try:
            resultado = subprocess.run(["ping", "-n", "1", "-w", "1000", ip],
                                   capture_output=True, text=True)

        except FileNotFoundError:
            print("No se encuentra el comando")
            sys.exit(1)

        if resultado.returncode == 0 and "TTL=" in resultado.stdout.upper():
            return True

        else:
            return False


    elif sistema == "Linux":

        try:
            resultado = subprocess.run(["ping", "-c", "1", "-W", "1", ip],
                                   capture_output=True, text=True)

        except FileNotFoundError:
            print("No se encuentra el comando")
            sys.exit(1)

        if resultado.returncode == 0:
            return True

        else:
            return False


    else:
        print("sistema no compatible")


def obtener_mac():

    sistema = os.name

    if sistema == "posix":

        try:
            resultado1 = subprocess.check_output(
                ["ip", "route", "show", "default"],
                text=True
            )

        except subprocess.CalledProcessError:
            print("ERROR al ejecutar el comando")
            sys.exit(1)

        except FileNotFoundError:
            print("No se encuentra el comando")
            sys.exit(1)

        if not resultado1.strip():
            print("ERROR, no hay ruta predeterminada")
            try:
                resultado2 = subprocess.check_output(
               ["ip", "link", "show"],
                    text=True)

            except subprocess.CalledProcessError:
                print("ERROR al ejecutar el comando")
                sys.exit(1)

            except FileNotFoundError:
                print("No se encuentra el comando")
                sys.exit(1)

            interfaz = ""
            for linea in resultado2.splitlines():
                palabras = linea.split()

                if len(palabras) >=3:
                    nombre = palabras[1].rstrip(":")
                    estado = palabras[2]

                    if nombre != "lo" and "UP" in estado:
                        interfaz = nombre
                        break

            if interfaz == "":
                print("ERROR, no se ha encontrado ninguna interfaz activa")
                sys.exit(1)

        else:
            try:
                ruta_tarjeta = resultado1.split()
                posicion = ruta_tarjeta.index("dev")
                interfaz = ruta_tarjeta[posicion + 1]

            except (ValueError, IndexError):
                print("Error en la MAC")
                sys.exit(1)

        try:
            resultado2 = subprocess.check_output(
                ["ip", "link", "show", "dev", interfaz],
                text=True
            )

        except subprocess.CalledProcessError:
            print("ERROR al ejecutar el comando")
            sys.exit(1)

        except FileNotFoundError:
            print("No se encuentra el comando")
            sys.exit(1)

        lineas = resultado2.splitlines()
        for i in lineas:
            if "link/ether" in i:
                palabras = i.split()
                mac = palabras[1]
                mac = mac.upper()
                return interfaz, mac

        print("ERROR al buscar la MAC")
        sys.exit(1)








    elif sistema == "nt":

        try:

            resultado1 = subprocess.check_output(

                ["powershell", "-Command",

                 "Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Sort-Object RouteMetric | Select-Object -First 1 -ExpandProperty InterfaceIndex"],

                text=True

            )


        except subprocess.CalledProcessError:

            print("ERROR al ejecutar el comando")

            sys.exit(1)


        except FileNotFoundError:

            print("No se encuentra el comando")

            sys.exit(1)

        if not resultado1.strip():

            print("ERROR, no hay ruta predeterminada")

            try:

                resultado1 = subprocess.check_output(

                    ["powershell", "-Command",

                     "Get-NetAdapter | Where-Object {$_.Status -eq 'Up'} | Select-Object -First 1 -ExpandProperty ifIndex"],

                    text=True

                )


            except subprocess.CalledProcessError:

                print("ERROR al ejecutar el comando")

                sys.exit(1)


            except FileNotFoundError:

                print("No se encuentra el comando")

                sys.exit(1)

        if not resultado1.strip():
            print("ERROR, no se ha encontrado ninguna interfaz activa")

            sys.exit(1)

        interfaz = resultado1.strip()

        try:

            resultado2 = subprocess.check_output(

                ["powershell", "-Command",

                 "(Get-NetAdapter -InterfaceIndex " + interfaz + ").MacAddress"],

                text=True

            )


        except subprocess.CalledProcessError:

            print("ERROR al ejecutar el comando")

            sys.exit(1)


        except FileNotFoundError:

            print("No se encuentra el comando")

            sys.exit(1)

        mac = resultado2.strip().upper().replace("-",":")

        if not mac:
            print("ERROR al encontrar la MAC")

            sys.exit(1)

        return interfaz, mac

    else:
        print("Sistema operativo no compatible")
        sys.exit(1)


def validar_ip(ip):
    ip_troceado = ip.split(".")

    if len(ip.split(".")) != 4:


        if len(ip.split(".")) <4:
            return False, "Falta uno o varios octetos"

        if len(ip.split(".")) >4:
            return False, "hay demasiados octetos"

    else:

        oct1, oct2, oct3, oct4 = ip_troceado

        for i in ip_troceado:
            if i == "":
                return False, "No puedes dejar octetos vacios"

        if not oct1.isdigit() or not oct1.isascii():
            return False, "el octeto 1 no contiene solo numeros"

        if not oct2.isdigit() or not oct2.isascii():
            return False, "el octeto 2 no contiene solo numeros"

        if not oct3.isdigit()or not oct3.isascii():
            return False, "el octeto 3 no contiene solo numeros"

        if not oct4.isdigit() or not oct4.isascii():
            return False, "el octeto 4 no contiene solo numeros"

        if oct1.startswith("0") and len(oct1) > 1:
            return False, "el octeto 1 contiene 0 a la izquierda"

        if oct2.startswith("0") and len(oct2) > 1:
            return False, "el octeto 2 contiene 0 a la izquierda"

        if oct3.startswith("0") and len(oct3) > 1:
            return False, "el octeto 3 contiene 0 a la izquierda"

        if oct4.startswith("0") and len(oct4) > 1:
            return False, "el octeto 4 contiene 0 a la izquierda"

        oct1, oct2, oct3, oct4 = int(oct1), int(oct2), int(oct3), int(oct4)


        if oct1 < 0 or oct1 > 255:
            return False, "El octeto 1 esta fuera del rango 0-255"

        if oct2 < 0 or oct2 > 255:
            return False, "El octeto 2 esta fuera del rango 0-255"

        if oct3 < 0 or oct3 > 255:
            return False, "El octeto 3 esta fuera del rango 0-255"

        if oct4 < 0 or oct4 > 255:
            return False, "El octeto 4 esta fuera del rango 0-255"

    return True, ""


def main():

    parser = argparse.ArgumentParser("Modulo Para validar IP y MAC y conexion en red")
    parser.add_argument("-ping", action="store_true")
    parser.add_argument("-ip",)
    #BOOLENAO
    parser.add_argument("-mac", action="store_true")

    if "-ping" in sys.argv:
        if sys.argv[1] != "-ping":
            print("Error: el modificador -ping tiene que ir primero")
            sys.exit(2)

        if len(sys.argv) < 4 or sys.argv[2] != "-ip":
            print("Error: el modificadro -ping debe de ir seguido de -ip <DIRECCION>")
            sys.exit(2)

    args = parser.parse_args()

    if not args.ip and not args.mac:
        parser.print_help()
        sys.exit(2)

    if args.ip:

        ip = str(args.ip)

        validacion, mensaje = validar_ip(ip)

        if validacion == False:
            print(mensaje)
            sys.exit(1)

        else:
            print("IP VALIDA")

            if args.ping:
                conexion = comprobar_host(ip)

                if conexion == True:
                    print(f"La maquina {ip} esta presente en la red")

                else:
                    print(f"La maquina {ip} no esta presente en la red")
                    sys.exit(3)

    if args.mac:

        interfaz, mac = obtener_mac()
        assert mac, "Debe de haber una mac valida"

        print(f"Interfaz: {interfaz}")
        print(f"MAC: {mac}")



if __name__ == "__main__":
    main()