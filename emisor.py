from redtool import validar_ip
from redtool import comprobar_host
import sys
import argparse
import socket
PUERTO = 5000

def recibir_mensaje(tuberia):

    try:
        respuesta = tuberia.recv(1024).decode()

    except socket.timeout:
        print("Error timeout...")
        sys.exit(1)

    except OSError:
        print("Error de Sistema...")
        sys.exit(1)

    return respuesta


def enviar_mensaje(ip, mensaje):

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as tuberia:
            tuberia.settimeout(5)
            tuberia.connect((ip, PUERTO))
            tuberia.sendall(mensaje.encode())
            print("Enviado....")
            respuesta = recibir_mensaje(tuberia)

    except socket.timeout:
        print("Error timeout...")
        sys.exit(1)

    except ConnectionRefusedError as e:
        print(f"Conexion bloqueada{e}")
        sys.exit(1)

    except OSError:
        print("Error de Sistema...")
        sys.exit(1)

    return respuesta


def validador_formato_comando(parser):
    if "-ip" in sys.argv:

        if len(sys.argv) != 5:
            print("ERROR en sintaxis del programa")
            sys.exit(1)

        elif sys.argv[1] != "-ping":
            print("-ping va primer de todo")
            sys.exit(1)

        elif str(sys.argv[3]) != "-msg":
            print("No hay ningun mensaje a mandar")
            sys.exit(1)


    args = parser.parse_args()

    if not args.ping and not args.msg:
        parser.print_help()
        sys.exit(2)

    return args


def ip_mensaje(args):

    ip = str(args.ping)
    mensaje = str(args.msg)

    return ip, mensaje

def main():


    parser = argparse.ArgumentParser(description="Emisor de mensajes")
    parser.add_argument("-ping", required=True, help="Introduce la IP de la maquina destino")
    parser.add_argument("-msg", required=True, help="Introduce el mensaje que quieres mandar")

    argumentos = validador_formato_comando(parser)

    ip, mensaje = ip_mensaje(argumentos)

    validacion_ip, mensaje_error = validar_ip(ip)




    if validacion_ip == True:
        conexion = comprobar_host(ip)
        if conexion == True:
            print("Maquina en red...")
            respuesta = enviar_mensaje(ip, mensaje)

            if respuesta == False:
                print("El receptor no mando respuesta escrita")
                sys.exit(1)

            else:
                print(f"Respuesta del receptor: {respuesta}")

        else:
            print("Maquina no en red")
    else:
        print("No Valida")

    print(mensaje)


if __name__ == "__main__":
    main()