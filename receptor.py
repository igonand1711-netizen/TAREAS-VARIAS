import sys
import argparse
import socket

PUERTO = 5000


def crear_servidor(puerto):

    try:
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.bind(("0.0.0.0", puerto))
        servidor.listen(1)
        servidor.settimeout(60)
        return servidor

    except OSError as e:
        print(f"NO SE PUDO CREAR EL SERVIDOR EN EL PUERTO: {puerto} {e}")
        sys.exit(1)


def esperar_conexion(servidor):

    try:
        conexion, direccion = servidor.accept()
        conexion.settimeout(5)
        return conexion, direccion

    except socket.timeout:
        print("Error timeout, nadie se ha conectado...")
        servidor.close()
        sys.exit(1)

    except OSError:
        print("Error de Sistema...")
        servidor.close()
        sys.exit(1)


def recibir_mensaje(conexion):

    try:
        mensaje = conexion.recv(1024).decode()

    except socket.timeout:
        print("Error timeout...")
        sys.exit(1)

    except OSError:
        print("Error de Sistema...")
        sys.exit(1)

    return mensaje


def enviar_respuesta(conexion, respuesta):

    try:
        conexion.sendall(respuesta.encode())

    except OSError:
        print("Error de Sistema...")
        sys.exit(1)


def main():

    parser = argparse.ArgumentParser(description="Receptor de mensajes")
    parser.add_argument("-msg", default="Mensaje recibido", help="Respuesta que se enviara al emisor")

    args = parser.parse_args()
    respuesta = args.msg.strip()

    if respuesta == "":
        print("La respuesta no puede estar vacia")
        sys.exit(1)

    servidor = crear_servidor(PUERTO)
    print(f"Esperando mensaje en puerto {PUERTO}...")

    conexion, direccion = esperar_conexion(servidor)
    print(f"Conexion de {direccion[0]}")

    mensaje = recibir_mensaje(conexion)

    if mensaje == "":
        print("El emisor cerro la conexion sin mensaje")
        conexion.close()
        servidor.close()
        sys.exit(1)

    print(f"Mensaje recibido: {mensaje}")

    enviar_respuesta(conexion, respuesta)
    print("Respuesta enviada...")

    conexion.close()
    servidor.close()


if __name__ == "__main__":
    main()